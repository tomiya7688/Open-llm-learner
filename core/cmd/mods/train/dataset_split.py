# データセットの split の生成（U521）。random・stratified・group-aware を seed つきで行う。
# {"責務":{"module":"行の列を train・validation・test に分ける。出力は split_check にそのまま渡せる"},
#  "処理":["割合を検査する","方式ごとに添字を分ける","分割ごとにファイルへ書ける形で返す"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"write_splits だけが書く"}}
import os
import random
from collections import defaultdict

SPLITS = ("train", "validation", "test")


# {"責務":{"check_ratios":"割合（train・validation・test）を検査して返す"},
#  "引数":{"ratios":"3 要素の割合"},"戻り値":"合計 1 に正規化した 3 要素のタプル","エラー":"負・合計 0・要素数違いは ValueError"}
def check_ratios(ratios):
    if len(ratios) != 3 or any(r < 0 for r in ratios) or sum(ratios) <= 0:
        raise ValueError("割合は 0 以上の 3 要素で、合計は 0 より大きくしてください")
    total = float(sum(ratios))
    return tuple(r / total for r in ratios)


# {"責務":{"_cut":"並べた単位の列を割合で三つに切る"},
#  "引数":{"units":"単位（添字のリスト）の列","ratios":"正規化済み割合"},"戻り値":"(train, validation, test) の単位の列"}
def _cut(units, ratios):
    n = len(units)
    a = int(round(n * ratios[0]))
    b = a + int(round(n * ratios[1]))
    return units[:a], units[a:b], units[b:]


# {"責務":{"split_indices":"行の添字を三つの分割に分ける"},
#  "処理":["random: 全体を seed で混ぜて切る","stratified: ラベルごとに混ぜて切り、結合する","group: グループ単位で混ぜて切る（同じグループは同じ分割）"],
#  "引数":{"n":"行数","ratios":"割合","seed":"乱数の種","method":"random・stratified・group","labels":"stratified のラベル列","groups":"group のグループ列"},
#  "戻り値":"{train, validation, test} の添字リストの辞書","エラー":"方式が不明・必要な列が無い・長さが違う時は ValueError"}
def split_indices(n, ratios=(0.8, 0.1, 0.1), seed=0, method="random", labels=None, groups=None):
    ratios = check_ratios(ratios)
    rng = random.Random(seed)
    result = {k: [] for k in SPLITS}
    if method == "random":
        idx = list(range(n))
        rng.shuffle(idx)
        parts = _cut(idx, ratios)
        for k, p in zip(SPLITS, parts):
            result[k] = sorted(p)
        return result
    key = labels if method == "stratified" else groups if method == "group" else None
    if method not in ("stratified", "group"):
        raise ValueError(f"分割の方式が不明です: {method}")
    if key is None or len(key) != n:
        raise ValueError("labels（または groups）が無いか、行数と合いません")
    buckets = defaultdict(list)
    for i, k in enumerate(key):
        buckets[k].append(i)
    names = sorted(buckets, key=str)  # 辞書の順に依らず seed で再現できるよう整列
    if method == "stratified":
        for name in names:
            members = buckets[name]
            rng.shuffle(members)
            for k, p in zip(SPLITS, _cut(members, ratios)):
                result[k].extend(p)
    else:
        rng.shuffle(names)
        # グループ単位に切る。大きさが偏る場合は件数の少ない分割へ足して目標に寄せる
        targets = [n * r for r in ratios]
        for name in names:
            members = buckets[name]
            k = max(range(3), key=lambda j: targets[j] - len(result[SPLITS[j]]))
            result[SPLITS[k]].extend(members)
    for k in SPLITS:
        result[k].sort()
    return result


# {"責務":{"make_split":"行の列から分割を作り、分割名→行のリストで返す"},
#  "引数":{"lines":"行の列","labels":"ラベル列（任意）","groups":"グループ列（任意）","そのほか":"split_indices と同じ"},
#  "戻り値":"{train, validation, test} の行リスト"}
def make_split(lines, ratios=(0.8, 0.1, 0.1), seed=0, method="random", labels=None, groups=None):
    idx = split_indices(len(lines), ratios, seed, method, labels, groups)
    return {k: [lines[i] for i in idx[k]] for k in SPLITS}


# {"責務":{"write_splits":"分割をファイルに書き、split_check に渡せるパスの辞書を返す"},
#  "引数":{"parts":"make_split の結果","outdir":"出力フォルダ"},"戻り値":"{train, validation, test: パス}（空の分割は含めない）","副作用":"ファイルを書く"}
def write_splits(parts, outdir):
    os.makedirs(outdir, exist_ok=True)
    paths = {}
    for k in SPLITS:
        if not parts[k]:
            continue
        p = os.path.join(outdir, f"{k}.txt")
        with open(p, "w", encoding="utf-8") as f:
            f.write("\n".join(parts[k]) + "\n")
        paths[k] = p
    return paths
