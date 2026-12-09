# N-gram Recipe（カウント表の言語モデル）。学習・生成・評価を、ニューラルの重みを使わずに行う。
# {"責務":{"module":"文字（バイト）列から n-gram の出現数を数え、加算スムージングで次の値の確率を出す"},
#  "処理":["学習: 文脈（長さ order-1）ごとに次の値の出現数を数える","評価: 加算スムージングの確率で平均の負の対数尤度を出す","生成: seed で決まる乱数で次の値を選ぶ"],
#  "補足":"重みは数表なので torch を使わない。語彙は 256（バイト）に固定する。"}
import math
import random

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


# {"責務":{"generate":"文脈から seed で決まる乱数により、指定数だけ次の値を出す"},
#  "処理":["prompt を履歴にする","履歴の末尾 order-1 個を文脈にし、確率に比例して次の値を選ぶ","履歴に足して繰り返す"],
#  "引数":{"table":"学習済みの表","prompt":"始めの値（bytes か int のリスト）","order":"窓の長さ","k":"加算の値","n":"出す数","seed":"乱数の種"},
#  "戻り値":"生成した値のリスト（prompt は含まない）"}
def generate(table, prompt, order, k, n, seed):
    rng = random.Random(seed)
    hist = list(prompt)
    out = []
    for _ in range(n):
        ctx = tuple(hist[-(order - 1) :]) if order > 1 else ()
        weights = [next_prob(table, ctx, v, k) for v in range(VOCAB)]
        nxt = rng.choices(range(VOCAB), weights=weights, k=1)[0]
        out.append(nxt)
        hist.append(nxt)
    return out
