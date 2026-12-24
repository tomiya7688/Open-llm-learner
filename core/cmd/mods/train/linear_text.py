# 線形テキスト分類（文字 n-gram の特徴・ソフトマックス回帰）。torch を使わず、ラベル付きの行から分類器を学習する。
# {"責務":{"module":"ラベル<TAB>文 の行から、文字 n-gram の特徴をハッシュして多クラス分類器を学習・予測・評価する"},
#  "処理":["文字 n-gram（1〜ngram_max）を、固定長のハッシュの番号へ写す","ソフトマックス回帰を確率的勾配降下で学習する","予測と正解率を返す"],
#  "補足":"重みは数の表で、torch を使わない。乱数は seed で固定し、同じ入力なら同じ結果になる。"}
import hashlib
import json

import catalog
import math
import os
import random
import datasets
import run_stop  # 評価の停止要求を一行ごとに確かめる（N307）
import import_capacity  # 取り込み前の容量確認（U1303・配線は U1313）
import char_split  # 文字単位の分割（U1310・取り込みの設定 chars で使う・U1315）

FORMAT = "open-llm-learner.linear-text"  # 成果物の形式名（linear.json の format）
FORMAT_VERSION = "1"
DIM_RANGE = (16, 65536)  # ハッシュの次元の許される範囲
NGRAM_RANGE = (1, 5)  # 文字 n-gram の長さの許される範囲


# {"責務":{"features":"文を文字 n-gram に分け、ハッシュで次元の番号へ写した（番号, 回数）の辞書を返す"},
#  "処理":["文の前後に区切りの印を付ける","n=1〜ngram_max の窓を動かし、md5 の先頭で番号を決める","番号ごとに回数を数える"],
#  "引数":{"text":"文字列","dim":"次元","ngram_max":"n-gram の最大の長さ"},
#  "戻り値":"{番号: 回数} の辞書"}
def features(text, dim, ngram_max):
    s = "\x02" + text + "\x03"
    feats = {}
    for n in range(1, ngram_max + 1):
        for i in range(len(s) - n + 1):
            gram = s[i : i + n].encode("utf-8", errors="surrogatepass")
            h = int.from_bytes(hashlib.md5(gram).digest()[:4], "little") % dim
            feats[h] = feats.get(h, 0) + 1
    return feats


# {"責務":{"softmax":"スコアを確率へ変える（最大値を引いて数値を安定させる）"},"引数":{"scores":"スコアのリスト"},"戻り値":"確率のリスト"}
def softmax(scores):
    m = max(scores)
    exps = [math.exp(x - m) for x in scores]
    total = sum(exps)
    return [e / total for e in exps]


# {"責務":{"scores":"特徴と重みからクラスごとのスコアを求める"},
#  "引数":{"weights":"クラス×次元の重み","bias":"クラスごとのバイアス","feats":"{番号: 回数}"},
#  "戻り値":"クラスごとのスコアのリスト"}
def scores(weights, bias, feats):
    out = []
    for c, row in enumerate(weights):
        out.append(bias[c] + sum(row[h] * v for h, v in feats.items()))
    return out


# {"責務":{"read_rows":"ラベル<TAB>文 の行を読み、(ラベル, 文) のリストを返す。取り込みの設定 chars が true の時は文を1文字ずつの列にする"},
#  "処理":["設定を検査する（chars は真偽値。無い時は false）","容量を確かめ、データを読んで行に分ける","chars が true の時だけ、文を char_split.split_chars で1文字ずつの列にする"],
#  "引数":{"path":"データのパス","options":"取り込みの設定の辞書（省略可）。キー chars（既定 false）：true で文字単位"},
#  "戻り値":"[(ラベル, 文)] のリスト（chars が true の時は 文 が1文字ずつの列）",
#  "副作用":{"ファイル":"データを読むだけ"},
#  "エラー":"タブが無い行・空のファイル・読めない時は ValueError。容量が足りない時も ValueError（理由と不足量を含み、取り込みは行わない・U1313）。options が辞書でない時・chars が真偽値でない時も ValueError（U1315）"}
def read_rows(path, options=None):
    # 設定は読み込みの前に検査する。省略と空の辞書は従来どおり（chars は既定で false）
    if options is None:
        options = {}
    if not isinstance(options, dict):
        raise ValueError("取り込みの設定は辞書で指定してください")
    chars = options.get("chars", False)
    if not isinstance(chars, bool):
        raise ValueError("chars は true か false で指定してください")
    # 取り込みを始める直前に容量を確かめる（U1313）。保存先は取り込み元と同じフォルダとして空きを読む
    if isinstance(path, str) and path:
        cap = import_capacity.check_import_capacity(path, os.path.dirname(os.path.abspath(path)))
        if not cap["fits"]:
            raise ValueError(f"取り込みを止めました: {cap['reason']}（不足 {cap['shortfall_bytes']} バイト）")
    try:
        with datasets.open_dataset(path) as f:
            lines = [ln.rstrip("\n") for ln in f if ln.strip()]
    except (OSError, UnicodeDecodeError, TypeError) as exc:
        raise ValueError(f"データを読めません: {exc}") from exc
    if not lines:
        raise ValueError("データが空です")
    rows = []
    for ln in lines:
        if "\t" not in ln:
            raise ValueError("各行は ラベル<TAB>文 の形にしてください")
        label, text = ln.split("\t", 1)
        if not label:
            raise ValueError("ラベルが空の行があります")
        rows.append((label, text))
    # 文字単位が選ばれた時だけ、文を1文字ずつの列に変える（既定の動きは変えない）
    if chars:
        rows = [(label, char_split.split_chars(text)) for label, text in rows]
    return rows


# {"責務":{"train":"ラベル付きの行から、ソフトマックス回帰を確率的勾配降下で学習する"},
#  "処理":["ラベルの一覧を作り、重みを 0 で初期化する","seed の乱数で行の順を決め、各行で勾配を一歩進める"],
#  "引数":{"rows":"(ラベル, 文) のリスト","dim":"次元","ngram_max":"n-gram の最大長","epochs":"学習の回数","lr":"学習率","seed":"乱数の種"},
#  "戻り値":"(ラベルのリスト, 重み, バイアス)"}
def train(rows, dim, ngram_max, epochs, lr, seed):
    labels = sorted({label for label, _ in rows})
    index = {label: i for i, label in enumerate(labels)}
    weights = [[0.0] * dim for _ in labels]
    bias = [0.0] * len(labels)
    data = [(index[label], features(text, dim, ngram_max)) for label, text in rows]
    rng = random.Random(seed)
    for _ in range(epochs):
        rng.shuffle(data)
        for y, feats in data:
            probs = softmax(scores(weights, bias, feats))
            for c in range(len(labels)):
                g = probs[c] - (1.0 if c == y else 0.0)
                bias[c] -= lr * g
                row = weights[c]
                for h, v in feats.items():
                    row[h] -= lr * g * v
    return labels, weights, bias


# {"責務":{"predict_one":"一つの文について、最も確率の高いラベルと確率を返す"},
#  "引数":{"model":"(ラベル, 重み, バイアス, 次元, n-gram 最大長)","text":"文"},
#  "戻り値":"(ラベル, 確率)"}
def predict_one(model, text):
    labels, weights, bias, dim, ngram_max = model
    probs = softmax(scores(weights, bias, features(text, dim, ngram_max)))
    best = max(range(len(labels)), key=lambda c: probs[c])
    return labels[best], probs[best]


# {"責務":{"save":"分類器を linear.json として保存する"},
#  "引数":{"out_dir":"保存先","labels":"ラベル","weights":"重み","bias":"バイアス","dim":"次元","ngram_max":"n-gram 最大長"}}
def save(out_dir, labels, weights, bias, dim, ngram_max, catalog_entry=None):
    os.makedirs(out_dir, exist_ok=True)
    body = {
        "format": FORMAT,
        "format_version": FORMAT_VERSION,
        "labels": labels,
        "dim": dim,
        "ngram_max": ngram_max,
        "bias": bias,
        "weights": weights,
    }
    if catalog_entry is not None:
        body["recipe_catalog"] = catalog_entry  # 公式カタログの id と版（読込みは使わない）
    with open(os.path.join(out_dir, "linear.json"), "w", encoding="utf-8") as f:
        json.dump(body, f, ensure_ascii=False)


# {"責務":{"load":"linear.json を読み、予測に使う (ラベル, 重み, バイアス, 次元, n-gram 最大長) を返す"},
#  "引数":{"model_dir":"成果物のフォルダ"},
#  "エラー":"形式・版・形が違う時は ValueError"}
def load(model_dir):
    if not isinstance(model_dir, str) or not model_dir:
        raise ValueError("model_dir を指定してください")
    try:
        with open(os.path.join(model_dir, "linear.json"), encoding="utf-8") as f:
            body = json.load(f)
    except (OSError, ValueError) as exc:
        raise ValueError(f"線形分類の成果物を読めません: {exc}") from exc
    if body.get("format") != FORMAT or body.get("format_version") != FORMAT_VERSION:
        raise ValueError("線形分類の成果物の形式・版が違います")
    labels, weights, bias = body["labels"], body["weights"], body["bias"]
    dim, ngram_max = body["dim"], body["ngram_max"]
    if len(weights) != len(labels) or len(bias) != len(labels):
        raise ValueError("成果物の重みとラベルの数が合いません")
    if any(len(row) != dim for row in weights):
        raise ValueError("成果物の重みの次元が合いません")
    return labels, weights, bias, dim, ngram_max


# {"責務":{"linear_train":"ラベル付きデータから分類器を学習して保存する（op: linear_train）"},
#  "処理":["dim・ngram_max・epochs・lr・seed を検査する","データを読んで学習する","linear.json を保存し、学習データの正解率を返す"],
#  "引数":{"req":"dataset・out_dir・dim（16〜65536、既定 4096）・ngram_max（1〜5、既定 3）・epochs（既定 5）・lr（正、既定 0.1）・seed（既定 0）"},
#  "戻り値":{"out_dir":"保存先","labels":"ラベルの数","train_accuracy":"学習データの正解率"},
#  "エラー":"不正な入力は ValueError"}
def linear_train(req):
    dim = req.get("dim", 4096)
    ngram_max = req.get("ngram_max", 3)
    epochs = req.get("epochs", 5)
    lr = req.get("lr", 0.1)
    seed = req.get("seed", 0)
    if not _int_in(dim, *DIM_RANGE):
        raise ValueError("dim は 16 から 65536 の整数で指定してください")
    if not _int_in(ngram_max, *NGRAM_RANGE):
        raise ValueError("ngram_max は 1 から 5 の整数で指定してください")
    if not _int_in(epochs, 1, 1000):
        raise ValueError("epochs は 1 から 1000 の整数で指定してください")
    if not isinstance(lr, (int, float)) or isinstance(lr, bool) or not lr > 0:
        raise ValueError("lr は正の数で指定してください")
    if not _int_in(seed, -(2**31), 2**31 - 1):
        raise ValueError("seed は整数で指定してください")
    out_dir = req.get("out_dir")
    if not isinstance(out_dir, str) or not out_dir:
        raise ValueError("out_dir を指定してください")
    # 公式カタログ（linear-tfidf）の id が指定されたら照合し、版を成果物に残す
    catalog_entry = catalog.match(req.get("recipe_id"), "linear-text")
    rows = read_rows(req.get("dataset"))
    labels, weights, bias = train(rows, dim, ngram_max, epochs, float(lr), seed)
    save(out_dir, labels, weights, bias, dim, ngram_max, catalog_entry)
    model = (labels, weights, bias, dim, ngram_max)
    correct = sum(1 for label, text in rows if predict_one(model, text)[0] == label)
    return {"out_dir": out_dir, "labels": len(labels), "train_accuracy": correct / len(rows)}


# {"責務":{"linear_predict":"文を一つ受け取り、ラベルと確率を返す（op: linear_predict）"},
#  "引数":{"req":"model_dir・text（文字列）"},
#  "戻り値":{"label":"ラベル","probability":"確率"}}
def linear_predict(req):
    text = req.get("text")
    if not isinstance(text, str):
        raise ValueError("text は文字列で指定してください")
    label, prob = predict_one(load(req.get("model_dir")), text)
    return {"label": label, "probability": prob}


# {"責務":{"linear_evaluate":"ラベル付きデータの正解率を返す（op: linear_evaluate）。停止要求が来たら、そこまでの結果に停止の印を付けて返す（N307）"},
#  "処理":["成果物と評価データを読む","行ごとに停止要求を確かめ、来ていれば止める","予測と正解を比べて数える"],
#  "引数":{"req":"model_dir・dataset（ラベル<TAB>文）"},
#  "戻り値":{"accuracy":"正解率（行が 0 なら None）","rows":"数えた行数","stopped":"停止で止まった時だけ真"},
#  "副作用":{"標準出力":"停止で止まった時だけ stopped の EVENT を一行出す"},
#  "補足":"停止の印は run_stop.run_registered の中でだけ立つ。登録が無い時は止まらない"}
def linear_evaluate(req):
    model = load(req.get("model_dir"))
    rows = read_rows(req.get("dataset"))
    correct = done = 0
    for label, text in rows:
        if run_stop.stop_requested():  # 停止要求は一行ごとに見る。そこまでの数で止める
            run_stop.emit_stopped({"rows": done, "kind": "linear_eval"})
            return {"accuracy": correct / done if done else None, "rows": done, "stopped": True}
        correct += predict_one(model, text)[0] == label
        done += 1
    return {"accuracy": correct / len(rows), "rows": len(rows)}


# {"責務":{"linear_report":"テキスト分類の判断を、ラベルごとの適合率・再現率・F1と混同表で返す（op: linear_report）"},
#  "処理":["成果物を読み、各行の正解と予測を組にする","組を judgment.report_from に渡して指標を作る"],
#  "引数":{"req":"model_dir と dataset（linear_evaluate と同じ行の形式）"},
#  "戻り値":{"accuracy":"正解率","labels":"ラベルごとの指標","confusion":"混同表","rows":"評価した行数"},
#  "エラー":"成果物・データの誤りは ValueError"}
def linear_report(req):
    import judgment
    model = load(req.get("model_dir"))
    rows = read_rows(req.get("dataset"))
    pairs = [(label, predict_one(model, text)[0]) for label, text in rows]
    return judgment.report_from(pairs)


# {"責務":{"_int_in":"値が整数で、範囲の中にあるかを確かめる"},"引数":{"v":"値","lo":"下限","hi":"上限"},"戻り値":"真偽値"}
def _int_in(v, lo, hi):
    return isinstance(v, int) and not isinstance(v, bool) and lo <= v <= hi
