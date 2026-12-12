# N-gram Recipe（カウント表の言語モデル）。学習・生成・評価を、ニューラルの重みを使わずに行う。
# {"責務":{"module":"文字（バイト）列から n-gram の出現数を数え、加算スムージングで次の値の確率を出す"},
#  "処理":["学習: 文脈（長さ order-1）ごとに次の値の出現数を数える","評価: 加算スムージングの確率で平均の負の対数尤度を出す","生成: seed で決まる乱数で次の値を選ぶ"],
#  "補足":"重みは数表なので torch を使わない。語彙は 256（バイト）に固定する。"}
import math
import random
import time

import stopping


# {"責務":{"GenerateTimeout":"生成の途中で期限（deadline）を超えたことを表す例外（U640）"},"フィールド":"なし","補足":"ValueError ではないので、入力の誤りとは区別できる"}
class GenerateTimeout(Exception):
    pass


VOCAB = 256  # バイト語彙。BPE を使わない単純な基準線


# {"責務":{"train_counts":"学習データの n-gram の出現数を表にする"},
#  "処理":["order の長さの窓を全位置で動かす","文脈をキー、次の値の数を値にして数える"],
#  "引数":{"data":"バイトの列（bytes か int のリスト）","order":"窓の長さ（2 以上）"},
#  "戻り値":"{文脈(tuple): {次の値: 数}} の辞書",
#  "エラー":"order が 2 未満、または data が order より短い時は ValueError"}
def train_counts(data, order):
    if order < 2:
        raise ValueError("order は 2 以上にしてください")
    ids = list(data)
    if len(ids) <= order - 1:
        raise ValueError("学習データが order より短すぎます")
    table = {}
    for i in range(len(ids) - order + 1):
        ctx = tuple(ids[i : i + order - 1])
        nxt = ids[i + order - 1]
        row = table.setdefault(ctx, {})
        row[nxt] = row.get(nxt, 0) + 1
    return table


# {"責務":{"next_prob":"文脈のあとに次の値が来る確率を、加算スムージングで返す"},
#  "処理":["文脈の出現数と、次の値の数を取る","(数 + k) / (文脈の総数 + k * 語彙) で割る"],
#  "引数":{"table":"train_counts の結果","ctx":"文脈（tuple）","nxt":"次の値","k":"加算の値（正）"},
#  "戻り値":"確率（0 より大きく 1 以下）"}
def next_prob(table, ctx, nxt, k):
    row = table.get(tuple(ctx), {})
    total = sum(row.values())
    return (row.get(nxt, 0) + k) / (total + k * VOCAB)


# {"責務":{"evaluate_nll":"データの平均の負の対数尤度（nat）を、加算スムージングで返す"},
#  "処理":["各位置で文脈を取り、正解の確率の対数を足す","データの評価数で割る"],
#  "引数":{"table":"学習済みの表","data":"評価するバイトの列","order":"窓の長さ","k":"加算の値"},
#  "戻り値":"平均の負の対数尤度（float）",
#  "エラー":"評価データが order より短い時は ValueError"}
def evaluate_nll(table, data, order, k):
    ids = list(data)
    if len(ids) <= order - 1:
        raise ValueError("評価データが order より短すぎます")
    total = 0.0
    count = 0
    for i in range(order - 1, len(ids)):
        ctx = ids[i - order + 1 : i]
        total += -math.log(next_prob(table, ctx, ids[i], k))
        count += 1
    return total / count


# {"責務":{"check_sampling":"生成の top_k・top_p・repetition_penalty を検査する（U458）"},
#  "引数":{"top_k":"0 以上の整数（0 は使わない）","top_p":"0 より大きく 1 以下（1 は使わない）","repetition_penalty":"0 より大きく 10 以下（1 は使わない）"},
#  "戻り値":"(top_k, top_p, repetition_penalty)","エラー":"範囲外・型違い・非有限は ValueError"}
def check_sampling(top_k, top_p, repetition_penalty):
    def num(v):
        return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)
    if not isinstance(top_k, int) or isinstance(top_k, bool) or top_k < 0:
        raise ValueError("top_k は 0 以上の整数で指定してください（0 は使わない）")
    if not num(top_p) or not (0.0 < top_p <= 1.0):
        raise ValueError("top_p は 0 より大きく 1 以下の数で指定してください（1 は使わない）")
    if not num(repetition_penalty) or not (0.0 < repetition_penalty <= 10.0):
        raise ValueError("repetition_penalty は 0 より大きく 10 以下の数で指定してください（1 は使わない）")
    return top_k, float(top_p), float(repetition_penalty)


# {"責務":{"_shape_weights":"次の値の確率へ、繰り返しの罰則・top_k・top_p を当てる（U458）"},
#  "処理":["履歴にある値の確率を repetition_penalty で割る","top_k が 1 以上なら確率の高い上位 k 個（同値は小さいバイト）以外を 0 にする","top_p が 1 未満なら、確率の降順で累積が top_p に届くまでだけ残す（最上位は残す）"],
#  "引数":{"weights":"長さ VOCAB の確率の列","hist":"履歴","top_k":"上位の個数","top_p":"累積確率の上限","penalty":"繰り返しの罰則"},
#  "戻り値":"絞った重みの列（rng.choices に渡せる。合計は正）"}
def _shape_weights(weights, hist, top_k, top_p, penalty):
    w = list(weights)
    if penalty != 1.0:
        for v in set(hist):
            if 0 <= v < VOCAB:
                w[v] /= penalty
    order = sorted(range(VOCAB), key=lambda v: (-w[v], v))
    if top_k > 0:
        order = order[:top_k]
    if top_p < 1.0:
        total = sum(w[v] for v in order)
        kept, acc = [], 0.0
        for v in order:
            if acc >= top_p * total and kept:
                break
            kept.append(v)
            acc += w[v]
        order = kept
    keep = set(order)
    return [w[v] if v in keep else 0.0 for v in range(VOCAB)]


# {"責務":{"generate":"文脈から seed で決まる乱数により、指定数だけ次の値を出す"},
#  "処理":["prompt を履歴にする","履歴の末尾 order-1 個を文脈にし、確率に比例して次の値を選ぶ","履歴に足して繰り返す"],
#  "引数":{"table":"学習済みの表","prompt":"始めの値（bytes か int のリスト）","order":"窓の長さ","k":"加算の値","n":"出す数","seed":"乱数の種","top_k":"上位の個数（0 は使わない）","top_p":"累積確率の上限（1 は使わない）","repetition_penalty":"繰り返しの罰則（1 は使わない。U458）"},
#  "戻り値":"生成した値のリスト（prompt は含まない）","エラー":"top_k・top_p・repetition_penalty が範囲外なら ValueError"}
def generate_iter(table, prompt, order, k, n, seed, top_k=0, top_p=1.0, repetition_penalty=1.0):
    # 一つずつ次の一字（バイト）を返す。同じ seed なら generate と同じ列になる（配信で段階的に返すため）
    top_k, top_p, penalty = check_sampling(top_k, top_p, repetition_penalty)
    shaped = bool(top_k) or top_p < 1.0 or penalty != 1.0  # 既定は従来と同じ（何もしない）
    rng = random.Random(seed)
    hist = list(prompt)
    for _ in range(n):
        ctx = tuple(hist[-(order - 1) :]) if order > 1 else ()
        weights = [next_prob(table, ctx, v, k) for v in range(VOCAB)]
        if shaped:
            weights = _shape_weights(weights, hist, top_k, top_p, penalty)
        nxt = rng.choices(range(VOCAB), weights=weights, k=1)[0]
        hist.append(nxt)
        yield nxt


# {"責務":{"generate":"generate_iter を最後まで集めてリストで返す"},"引数":"generate_iter と同じ","戻り値":"生成した値のリスト"}
def generate(table, prompt, order, k, n, seed, top_k=0, top_p=1.0, repetition_penalty=1.0):
    return list(generate_iter(table, prompt, order, k, n, seed, top_k, top_p, repetition_penalty))


FORMAT = "open-llm-learner.ngram"  # 成果物の形式名（ngram.json の format）
FORMAT_VERSION = "1"
ORDER_RANGE = (2, 8)  # 窓の長さの許される範囲（大きすぎると表が膨らむため）


# {"責務":{"read_dataset":"学習・評価用のバイト列を読む"},
#  "引数":{"path":"データのパス"},"戻り値":"bytes","エラー":"空・読めない時は ValueError"}
def read_dataset(path):
    try:
        with open(path, "rb") as f:
            data = f.read()
    except OSError as exc:
        raise ValueError(f"データを読めません: {exc}") from exc
    if not data:
        raise ValueError("データが空です")
    return data


# {"責務":{"ngram_train":"n-gram の表を作り ngram.json として保存する（op: ngram_train）"},
#  "処理":["order と k を検査する","データを読んで表を作る","format と表を ngram.json へ書く","学習データの平均の負の対数尤度を返す"],
#  "引数":{"req":"dataset（データのパス）・out_dir（保存先）・order（2〜8、既定 3）・k（正の数、既定 0.1）"},
#  "戻り値":{"out_dir":"保存先","order":"窓の長さ","contexts":"文脈の数","train_nll":"学習データの平均負の対数尤度"},
#  "エラー":"不正な入力は ValueError"}
def ngram_train(req):
    import json
    import os

    order = req.get("order", 3)
    k = req.get("k", 0.1)
    if not isinstance(order, int) or isinstance(order, bool) or not (ORDER_RANGE[0] <= order <= ORDER_RANGE[1]):
        raise ValueError("order は 2 から 8 の整数で指定してください")
    if not isinstance(k, (int, float)) or isinstance(k, bool) or not k > 0:
        raise ValueError("k は正の数で指定してください")
    data = read_dataset(req.get("dataset"))
    table = train_counts(data, order)
    out_dir = req.get("out_dir")
    if not isinstance(out_dir, str) or not out_dir:
        raise ValueError("out_dir を指定してください")
    os.makedirs(out_dir, exist_ok=True)
    body = {
        "format": FORMAT,
        "format_version": FORMAT_VERSION,
        "order": order,
        "k": float(k),
        "vocab": VOCAB,
        # 文脈は 16 進の文字列にして、JSON のキーに使えるようにする
        "counts": {bytes(ctx).hex(): {str(v): c for v, c in row.items()} for ctx, row in table.items()},
    }
    with open(os.path.join(out_dir, "ngram.json"), "w", encoding="utf-8") as f:
        json.dump(body, f, ensure_ascii=False)
    return {
        "out_dir": out_dir,
        "order": order,
        "contexts": len(table),
        "train_nll": evaluate_nll(table, data, order, float(k)),
    }


# {"責務":{"ngram_load":"ngram.json を読み、表・窓の長さ・k を返す"},
#  "引数":{"model_dir":"成果物のフォルダ"},
#  "戻り値":"(表, order, k)",
#  "エラー":"形式・版・表の形が違う時は ValueError"}
def ngram_load(model_dir):
    import json
    import os

    with open(os.path.join(model_dir, "ngram.json"), encoding="utf-8") as f:
        body = json.load(f)
    if body.get("format") != FORMAT or body.get("format_version") != FORMAT_VERSION:
        raise ValueError("n-gram の成果物の形式・版が違います")
    order, k = body.get("order"), body.get("k")
    if not isinstance(order, int) or not (ORDER_RANGE[0] <= order <= ORDER_RANGE[1]):
        raise ValueError("成果物の order が不正です")
    if not isinstance(k, (int, float)) or not k > 0:
        raise ValueError("成果物の k が不正です")
    table = {}
    for key, row in body.get("counts", {}).items():
        ctx = tuple(bytes.fromhex(key))
        if len(ctx) != order - 1:
            raise ValueError("成果物の文脈の長さが order と合いません")
        table[ctx] = {int(v): int(c) for v, c in row.items()}
    return table, order, float(k)


# {"責務":{"ngram_evaluate":"データの平均の負の対数尤度と困惑度を返す（op: ngram_evaluate）"},
#  "引数":{"req":"model_dir（成果物）・dataset（評価データ）"},
#  "戻り値":{"nll":"平均の負の対数尤度（nat）","perplexity":"exp(nll)","bytes":"評価したバイト数"}}
def ngram_evaluate(req):
    table, order, k = ngram_load(need(req, "model_dir"))
    data = read_dataset(req.get("dataset"))
    nll = evaluate_nll(table, data, order, k)
    return {"nll": nll, "perplexity": math.exp(nll), "bytes": len(data)}


def _byte_label(b):
    # {"責務":{"_byte_label":"バイトを報告用の名前にする（印字できる ASCII はそのまま、それ以外は 0x 形式）"},
    #  "引数":{"b":"0〜255 のバイト値"},"戻り値":"名前（str）"}
    return chr(b) if 32 <= b < 127 else "0x%02x" % b


# {"責務":{"ngram_report":"データの各位置で最も確率の高いバイトを予測し、正解率・バイトごとの指標・混同表を返す（op: ngram_report）"},
#  "処理":["各位置で、直前の order-1 バイトを文脈として最も確率の高いバイトを選ぶ（同じ値は小さいバイトを選ぶ）","予測と正解の組を judgment.report_from に渡す"],
#  "引数":{"req":"model_dir と dataset（テキストのファイル）"},
#  "戻り値":{"accuracy":"次のバイトの正解率","labels":"バイトごとの適合率・再現率・F1・件数","confusion":"混同表","rows":"評価した予測の数"},
#  "エラー":"成果物・データの誤りは ValueError。データが order-1 以下の長さの時も ValueError"}
def ngram_report(req):
    import judgment
    table, order, k = ngram_load(need(req, "model_dir"))
    data = read_dataset(req.get("dataset"))
    if len(data) <= order - 1:
        raise ValueError("評価データが order より短すぎます")
    pairs = []
    for i in range(order - 1, len(data)):
        ctx = tuple(data[i - order + 1:i])
        row = table.get(ctx, {})
        best = max(range(VOCAB), key=lambda b: (row.get(b, 0), -b))
        pairs.append((_byte_label(data[i]), _byte_label(best)))
    return judgment.report_from(pairs)


# {"責務":{"ngram_generate":"プロンプトから n-gram で続きを生成する（op: ngram_generate）"},
#  "引数":{"req":"model_dir・prompt（UTF-8 の文字列）・max_new_tokens（1〜4096）・seed（整数、既定 0）・top_k・top_p・repetition_penalty（任意）"},
#  "戻り値":{"text":"生成した文字列（UTF-8 として戻せた部分）","tokens":"生成したバイト数"}}
def ngram_generate(req):
    # deadline（time.monotonic の値、省略可）を超えたら、字の間で GenerateTimeout を送出する（U640）
    table, order, k = ngram_load(need(req, "model_dir"))
    prompt = req.get("prompt")
    if not isinstance(prompt, str):
        raise ValueError("prompt は文字列で指定してください")
    n = req.get("max_new_tokens")
    if not isinstance(n, int) or isinstance(n, bool) or not (1 <= n <= 4096):
        raise ValueError("max_new_tokens は 1 から 4096 の整数で指定してください")
    seed = req.get("seed", 0)
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise ValueError("seed は整数で指定してください")
    stops = stopping.check_stops(req.get("stop"))
    deadline = req.get("deadline")
    if deadline is None:
        out = generate(table, prompt.encode("utf-8"), order, k, n, seed,
                       req.get("top_k", 0), req.get("top_p", 1.0), req.get("repetition_penalty", 1.0))
    else:
        out = []
        for v in generate_iter(table, prompt.encode("utf-8"), order, k, n, seed,
                               req.get("top_k", 0), req.get("top_p", 1.0), req.get("repetition_penalty", 1.0)):
            out.append(v)
            if time.monotonic() > deadline:  # 字の間で期限を確かめる
                raise GenerateTimeout("生成の途中で時間の予算を超えました")
    cut = stopping.cut_at_stop(bytes(out).decode("utf-8", errors="replace"), stops)
    return {"text": cut["text"], "tokens": len(out), "stopped": cut["stopped"]}


# {"責務":{"need":"必要な文字列の項目があるかを確かめて返す"},"引数":{"req":"入力","key":"項目名"},"戻り値":"文字列","エラー":"無い・空の時は ValueError"}
def need(req, key):
    value = req.get(key)
    if not isinstance(value, str) or not value:
        raise ValueError(f"{key} を指定してください")
    return value
