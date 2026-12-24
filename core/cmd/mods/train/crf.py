# 線形連鎖 CRF（系列ラベル付け）。文字ごとの特徴と、ラベル間の遷移を持つ。torch を使わず、前向き・後ろ向きで勾配を出す。
# {"責務":{"module":"文字列の各文字にラベルを付ける CRF を学習・復号・評価する"},
#  "処理":["文字ごとに特徴（文字・前後の文字）を立てる","前向き・後ろ向きで対数分配関数と周辺確率を求め、確率的勾配で学習する","Viterbi でもっとも確からしいラベル列を求める"],
#  "補足":"データは 1 行に「文字TAB ラベル」を並べ、空行で文を区切る。乱数は seed で固定する。"}
import json
import math
import os
import random
import datasets
import run_stop  # 評価の停止要求を一系列ごとに確かめる（N307）

FORMAT = "open-llm-learner.crf"  # 成果物の形式名（crf.json の format）
FORMAT_VERSION = "1"


# {"責務":{"char_feats":"位置 i の文字の特徴（文字・前の文字・次の文字）の名前のリストを返す"},
#  "引数":{"seq":"文字のリスト","i":"位置"},"戻り値":"特徴名のリスト"}
def char_feats(seq, i):
    prev = seq[i - 1] if i > 0 else "<s>"
    nxt = seq[i + 1] if i + 1 < len(seq) else "</s>"
    return [f"w={seq[i]}", f"p={prev}", f"n={nxt}"]


# {"責務":{"read_sequences":"空行で区切られた（文字, ラベル）の文を読む"},
#  "引数":{"path":"データのパス"},"戻り値":"[[(文字, ラベル)]]",
#  "エラー":"形が違う行・空のファイルは ValueError"}
def read_sequences(path):
    if not isinstance(path, str) or not path:
        raise ValueError("dataset を指定してください")
    try:
        with datasets.open_dataset(path) as f:
            lines = f.read().split("\n")
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError(f"データを読めません: {exc}") from exc
    seqs, cur = [], []
    for ln in lines:
        if ln == "":
            if cur:
                seqs.append(cur)
                cur = []
            continue
        if "\t" not in ln:
            raise ValueError("各行は 文字<TAB>ラベル の形にしてください")
        ch, label = ln.split("\t", 1)
        if len(ch) != 1 or not label:
            raise ValueError("文字は 1 文字、ラベルは空でない必要があります")
        cur.append((ch, label))
    if cur:
        seqs.append(cur)
    if not seqs:
        raise ValueError("データが空です")
    return seqs


# {"責務":{"forward_backward":"前向き・後ろ向きの対数値を求め、系列の対数分配関数と周辺確率を返す"},
#  "処理":["各位置のスコア（特徴の重みの和）と遷移の重みを足し合わせる","log-sum-exp で前向き・後ろ向きを作る"],
#  "引数":{"emit":"位置ごとのラベルのスコアの表","trans":"遷移の表（前のラベル×次のラベル）"},
#  "戻り値":"(log Z, 位置ごとのラベルの周辺確率, 遷移の周辺確率の和の表)"}
def forward_backward(emit, trans):
    n, k = len(emit), len(trans)
    alpha = [[0.0] * k for _ in range(n)]
    beta = [[0.0] * k for _ in range(n)]
    alpha[0] = list(emit[0])
    for t in range(1, n):
        for j in range(k):
            alpha[t][j] = emit[t][j] + _lse([alpha[t - 1][i] + trans[i][j] for i in range(k)])
    for t in range(n - 2, -1, -1):
        for i in range(k):
            beta[t][i] = _lse([trans[i][j] + emit[t + 1][j] + beta[t + 1][j] for j in range(k)])
    logz = _lse(alpha[n - 1])
    marg = [[math.exp(alpha[t][j] + beta[t][j] - logz) for j in range(k)] for t in range(n)]
    pair = [[0.0] * k for _ in range(k)]
    for t in range(n - 1):
        for i in range(k):
            for j in range(k):
                pair[i][j] += math.exp(alpha[t][i] + trans[i][j] + emit[t + 1][j] + beta[t + 1][j] - logz)
    return logz, marg, pair


# {"責務":{"_lse":"log(sum(exp(x))) を、最大値を引いて数値を安定させて返す"},"引数":{"xs":"数のリスト"},"戻り値":"float"}
def _lse(xs):
    m = max(xs)
    return m + math.log(sum(math.exp(x - m) for x in xs))


# {"責務":{"emissions":"系列の各位置のラベルスコア（特徴の重みの和）を作る"},
#  "引数":{"seq":"文字のリスト","w":"特徴名→ラベルごとの重み（dict）","labels":"ラベルのリスト"},
#  "戻り値":"位置×ラベルのスコアの表"}
def emissions(seq, w, labels):
    table = []
    for i in range(len(seq)):
        row = [0.0] * len(labels)
        for f in char_feats(seq, i):
            if f in w:
                for c in range(len(labels)):
                    row[c] += w[f][c]
        table.append(row)
    return table


# {"責務":{"viterbi":"最もスコアの高いラベル列を求める"},
#  "引数":{"emit":"位置×ラベルのスコア","trans":"遷移の表"},"戻り値":"ラベル番号のリスト"}
def viterbi(emit, trans):
    n, k = len(emit), len(trans)
    if n == 0:
        return []
    score = list(emit[0])
    back = []
    for t in range(1, n):
        new, ptr = [], []
        for j in range(k):
            best_i = max(range(k), key=lambda i: score[i] + trans[i][j])
            new.append(score[best_i] + trans[best_i][j] + emit[t][j])
            ptr.append(best_i)
        score = new
        back.append(ptr)
    last = max(range(k), key=lambda j: score[j])
    path = [last]
    for ptr in reversed(back):
        path.append(ptr[path[-1]])
    path.reverse()
    return path


# {"責務":{"crf_train":"系列データで CRF を学習し crf.json を保存する（op: crf_train）"},
#  "処理":["設定を検査する","ラベルと特徴の表を作る","seed の乱数で文の順を決め、対数尤度の勾配で一歩ずつ更新する","学習データの文字単位の正解率を返す"],
#  "引数":{"req":"dataset・out_dir・epochs（1〜200、既定 5）・lr（正、既定 0.1）・seed（既定 0）"},
#  "戻り値":{"out_dir":"保存先","labels":"ラベルの数","train_accuracy":"文字単位の正解率"},
#  "エラー":"不正な入力は ValueError"}
def crf_train(req):
    epochs, lr, seed = req.get("epochs", 5), req.get("lr", 0.1), req.get("seed", 0)
    if not _int_in(epochs, 1, 200) or not isinstance(lr, (int, float)) or isinstance(lr, bool) or not lr > 0:
        raise ValueError("epochs は 1 から 200、lr は正の数で指定してください")
    if not _int_in(seed, -(2**31), 2**31 - 1):
        raise ValueError("seed は整数で指定してください")
    out_dir = req.get("out_dir")
    if not isinstance(out_dir, str) or not out_dir:
        raise ValueError("out_dir を指定してください")
    seqs = read_sequences(req.get("dataset"))
    labels = sorted({lab for seq in seqs for _, lab in seq})
    index = {lab: i for i, lab in enumerate(labels)}
    k = len(labels)
    w = {}
    trans = [[0.0] * k for _ in range(k)]
    rng = random.Random(seed)
    order = list(range(len(seqs)))
    for _ in range(epochs):
        rng.shuffle(order)
        for si in order:
            chars = [c for c, _ in seqs[si]]
            gold = [index[lab] for _, lab in seqs[si]]
            for i in range(len(chars)):
                for f in char_feats(chars, i):
                    w.setdefault(f, [0.0] * k)
            emit = emissions(chars, w, labels)
            _, marg, pair = forward_backward(emit, trans)
            for t in range(len(chars)):
                for c in range(k):
                    g = marg[t][c] - (1.0 if gold[t] == c else 0.0)
                    if g == 0.0:
                        continue
                    for f in char_feats(chars, t):
                        w[f][c] -= lr * g
            for i in range(k):
                for j in range(k):
                    trans[i][j] -= lr * pair[i][j]
            for t in range(len(chars) - 1):
                trans[gold[t]][gold[t + 1]] += lr
    os.makedirs(out_dir, exist_ok=True)
    body = {"format": FORMAT, "format_version": FORMAT_VERSION, "labels": labels, "weights": w, "trans": trans}
    with open(os.path.join(out_dir, "crf.json"), "w", encoding="utf-8") as f:
        json.dump(body, f, ensure_ascii=False)
    model = (labels, w, trans)
    correct = total = 0
    for seq in seqs:
        pred = [labels[c] for c in decode(model, [c for c, _ in seq])]
        for (_, lab), p in zip(seq, pred):
            total += 1
            correct += lab == p
    return {"out_dir": out_dir, "labels": k, "train_accuracy": correct / total}


# {"責務":{"decode":"文字列のラベル番号の列を Viterbi で求める"},
#  "引数":{"model":"(ラベル, 重み, 遷移)","chars":"文字のリスト"},"戻り値":"ラベル番号のリスト"}
def decode(model, chars):
    labels, w, trans = model
    return viterbi(emissions(chars, w, labels), trans)


# {"責務":{"load":"crf.json を読み、(ラベル, 重み, 遷移) を返す"},"引数":{"model_dir":"成果物のフォルダ"},"エラー":"形式・版が違う時は ValueError"}
def load(model_dir):
    if not isinstance(model_dir, str) or not model_dir:
        raise ValueError("model_dir を指定してください")
    try:
        with open(os.path.join(model_dir, "crf.json"), encoding="utf-8") as f:
            body = json.load(f)
    except (OSError, ValueError) as exc:
        raise ValueError(f"CRF の成果物を読めません: {exc}") from exc
    if body.get("format") != FORMAT or body.get("format_version") != FORMAT_VERSION:
        raise ValueError("CRF の成果物の形式・版が違います")
    labels, weights, trans = body.get("labels"), body.get("weights"), body.get("trans")
    # 形を確かめる。ラベル数と遷移の表（ラベル数×ラベル数）・各素性の重み（ラベル数）が合わなければ拒否する。
    if not isinstance(labels, list) or not labels:
        raise ValueError("CRF の成果物のラベルが不正です")
    k = len(labels)
    if not isinstance(trans, list) or len(trans) != k or any(not isinstance(r, list) or len(r) != k for r in trans):
        raise ValueError("CRF の成果物の遷移の表の形が、ラベル数と合いません")
    if not isinstance(weights, dict):
        raise ValueError("CRF の成果物の重みが不正です")
    for feat, row in weights.items():
        if not isinstance(row, list) or len(row) != k:
            raise ValueError(f"CRF の成果物の重みの長さが、ラベル数と合いません: {feat}")
    return labels, weights, trans


# {"責務":{"crf_predict":"文字列にラベルを付けて返す（op: crf_predict）"},
#  "引数":{"req":"model_dir・text（文字列）"},"戻り値":{"labels":"文字ごとのラベルのリスト"}}
def crf_predict(req):
    text = req.get("text")
    if not isinstance(text, str) or not text:
        raise ValueError("text は空でない文字列で指定してください")
    model = load(req.get("model_dir"))
    labels = model[0]
    return {"labels": [labels[c] for c in decode(model, list(text))]}


# {"責務":{"crf_evaluate":"データの文字単位の正解率を返す（op: crf_evaluate）。停止要求が来たら、そこまでの結果に停止の印を付けて返す（N307）"},
#  "処理":["成果物と評価データを読む","系列ごとに停止要求を確かめ、来ていれば止める","文字ごとに正解と比べて数える"],
#  "引数":{"req":"model_dir・dataset（文字TAB ラベル、空行で文を区切る）"},
#  "戻り値":{"accuracy":"正解率（文字数が 0 なら None）","chars":"評価した文字数","stopped":"停止で止まった時だけ真"},
#  "副作用":{"標準出力":"停止で止まった時だけ stopped の EVENT を一行出す"},
#  "補足":"停止の印は run_stop.run_registered の中でだけ立つ。登録が無い時は止まらない"}
def crf_evaluate(req):
    model = load(req.get("model_dir"))
    seqs = read_sequences(req.get("dataset"))
    labels = model[0]
    correct = total = 0
    for seq in seqs:
        if run_stop.stop_requested():  # 停止要求は一系列ごとに見る。そこまでの数で止める
            run_stop.emit_stopped({"chars": total, "kind": "crf_eval"})
            return {"accuracy": correct / total if total else None, "chars": total, "stopped": True}
        pred = [labels[c] for c in decode(model, [c for c, _ in seq])]
        for (_, lab), p in zip(seq, pred):
            total += 1
            correct += lab == p
    return {"accuracy": correct / total, "chars": total}


# {"責務":{"_int_in":"値が整数で、範囲の中にあるかを確かめる"},"引数":{"v":"値","lo":"下限","hi":"上限"},"戻り値":"真偽値"}
def _int_in(v, lo, hi):
    return isinstance(v, int) and not isinstance(v, bool) and lo <= v <= hi


# {"責務":{"crf_report":"系列ラベルの評価を文字ごとの判断の詳細（正解率・ラベル別の指標・混同行列）で返す（op: crf_report）"},
#  "処理":["成果物と系列を読む","各系列を復号し、文字ごとの（正解, 予測）の組を集める","judgment.report_from で指標を組む"],
#  "引数":{"req":"model_dir と dataset（系列の読み方は crf_evaluate と同じ）"},
#  "戻り値":{"accuracy":"文字の正解率","rows":"文字数","labels":"ラベルごとの指標","confusion":"混同行列"},
#  "エラー":"成果物・データの誤りは ValueError"}
def crf_report(req):
    import judgment
    model = load(req.get("model_dir"))
    seqs = read_sequences(req.get("dataset"))
    labels = model[0]
    pairs = []
    for seq in seqs:
        pred = [labels[c] for c in decode(model, [c for c, _ in seq])]
        pairs.extend((lab, p) for (_, lab), p in zip(seq, pred))
    return judgment.report_from(pairs)
