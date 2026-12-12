# データセットの split の生成（U521）。random・stratified・group-aware を seed つきで行い、time（時刻順）も行う（U549）。
# {"責務":{"module":"行の列を train・validation・test に分ける。出力は split_check にそのまま渡せる"},
#  "処理":["割合を検査する","方式ごとに添字を分ける","分割ごとにファイルへ書ける形で返す"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"write_splits だけが書く"}}
import datetime
import json
import os
import random
from collections import defaultdict

SPLITS = ("train", "validation", "test")
GROUP_COLUMN_METHODS = ("project", "repository")  # 列の値（プロジェクト名・リポジトリ名）の単位で分ける方式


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


# {"責務":{"_time_value":"1 つの時刻を比べられる数（秒）にする"},
#  "引数":{"v":"数値（bool を除く）か ISO 8601 の文字列","where":"エラー表示用の行番号"},"戻り値":"float の秒（タイムゾーン無しの文字列は UTC とみなす）",
#  "エラー":"None・空・数でも ISO でもない・NaN/無限大は ValueError","補足":"黙って捨てずに止める"}
def _time_value(v, where):
    if isinstance(v, bool) or v is None:
        raise ValueError(f"{where} 行目の時刻がありません")
    if isinstance(v, (int, float)):
        t = float(v)
    elif isinstance(v, str) and v.strip():
        try:
            t = float(v)
        except ValueError:
            try:
                d = datetime.datetime.fromisoformat(v.strip().replace("Z", "+00:00"))
            except ValueError:
                raise ValueError(f"{where} 行目の時刻が読めません: {v!r}")
            if d.tzinfo is None:
                d = d.replace(tzinfo=datetime.timezone.utc)
            t = d.timestamp()
    else:
        raise ValueError(f"{where} 行目の時刻がありません")
    if t != t or t in (float("inf"), float("-inf")):
        raise ValueError(f"{where} 行目の時刻が有限の値ではありません")
    return t


# {"責務":{"times_from_jsonl":"JSON Lines の各行から、指定した列の時刻を取り出す"},
#  "引数":{"lines":"JSON Lines の行の列","column":"時刻の列名（既定 timestamp）"},"戻り値":"行ごとの時刻（float の秒）の列",
#  "エラー":"JSON でない行・列が無い行・壊れた時刻は ValueError（行番号つき）"}
def times_from_jsonl(lines, column="timestamp"):
    out = []
    for i, line in enumerate(lines, 1):
        try:
            obj = json.loads(line)
        except ValueError:
            raise ValueError(f"{i} 行目が JSON として読めません")
        if not isinstance(obj, dict) or column not in obj:
            raise ValueError(f"{i} 行目に時刻の列 {column!r} がありません")
        out.append(_time_value(obj[column], i))
    return out


# {"責務":{"_time_split":"時刻の昇順に並べ、同じ時刻の行を同じ側に入れて三つに切る"},
#  "引数":{"times":"行ごとの時刻","ratios":"正規化済み割合"},"戻り値":"{train, validation, test} の添字リスト（昇順）",
#  "エラー":"時刻の数が行数と違う・壊れた時刻は ValueError","補足":"同時刻の塊は割合の目標に近い側へ入れる。順序は時刻の昇順で、前が train・後ろが test"}
def _time_split(times, ratios):
    vals = [_time_value(t, i) for i, t in enumerate(times, 1)]
    buckets = defaultdict(list)
    for i, t in enumerate(vals):
        buckets[t].append(i)
    n = len(vals)
    result = {k: [] for k in SPLITS}
    side = 0
    done = 0
    for t in sorted(buckets):
        members = buckets[t]
        # 次の塊を入れた後の累計が、現在の側の終端を超えるなら、より近い方に寄せて側を進める
        while side < 2:
            edge = n * sum(ratios[: side + 1])
            if done + len(members) / 2.0 > edge:
                side += 1
            else:
                break
        result[SPLITS[side]].extend(members)
        done += len(members)
    for k in SPLITS:
        result[k].sort()
    return result


# {"責務":{"_check_group_values":"project・repository の列の値が、空でない文字列か整数であることを確かめる"},
#  "引数":{"values":"行ごとの値","method":"方式名（エラー表示用）"},"戻り値":"なし",
#  "エラー":"None・空文字・空白だけ・bool・文字列と整数以外・NaN は ValueError（行番号つき）","補足":"空の group を黙って一つの塊にせず止める"}
def _check_group_values(values, method):
    for i, v in enumerate(values, 1):
        ok = (isinstance(v, str) and v.strip() != "") or (isinstance(v, int) and not isinstance(v, bool))
        if not ok:
            raise ValueError(f"{i} 行目の {method} が空か、文字列・整数ではありません")


# {"責務":{"groups_from_jsonl":"JSON Lines の各行から、project・repository などの列の値を取り出す"},
#  "引数":{"lines":"JSON Lines の行の列","column":"列名（例 project・repository）"},"戻り値":"行ごとの値の列（空の値の検査は split_indices が行う）",
#  "エラー":"JSON でない行・オブジェクトでない行・列が無い行は ValueError（行番号つき）"}
def groups_from_jsonl(lines, column="project"):
    out = []
    for i, line in enumerate(lines, 1):
        try:
            obj = json.loads(line)
        except ValueError:
            raise ValueError(f"{i} 行目が JSON として読めません")
        if not isinstance(obj, dict) or column not in obj:
            raise ValueError(f"{i} 行目に列 {column!r} がありません")
        out.append(obj[column])
    return out


# {"責務":{"split_indices":"行の添字を三つの分割に分ける"},
#  "処理":["project・repository: groups（その列の値）が空でないことを確かめ、group と同じく値の単位で切る","random: 全体を seed で混ぜて切る","stratified: ラベルごとに混ぜて切り、結合する","group: グループ単位で混ぜて切る（同じグループは同じ分割）","time: 時刻の昇順に切る（同時刻は同じ分割。seed は使わない）"],
#  "引数":{"n":"行数","ratios":"割合","seed":"乱数の種","method":"random・stratified・group・project・repository・time","labels":"stratified のラベル列","groups":"group のグループ列","times":"time の時刻列（数値か ISO 8601）"},
#  "戻り値":"{train, validation, test} の添字リストの辞書","エラー":"方式が不明・必要な列が無い・長さが違う時は ValueError"}
def split_indices(n, ratios=(0.8, 0.1, 0.1), seed=0, method="random", labels=None, groups=None, times=None):
    ratios = check_ratios(ratios)
    if method == "time":
        if times is None or len(times) != n:
            raise ValueError("times（時刻）が無いか、行数と合いません")
        return _time_split(times, ratios)
    rng = random.Random(seed)
    result = {k: [] for k in SPLITS}
    if method == "random":
        idx = list(range(n))
        rng.shuffle(idx)
        parts = _cut(idx, ratios)
        for k, p in zip(SPLITS, parts):
            result[k] = sorted(p)
        return result
    if method not in ("stratified", "group") + GROUP_COLUMN_METHODS:
        raise ValueError(f"分割の方式が不明です: {method}")
    key = labels if method == "stratified" else groups
    if key is None or len(key) != n:
        raise ValueError("labels（または groups）が無いか、行数と合いません")
    if method in GROUP_COLUMN_METHODS:
        _check_group_values(key, method)
        method = "group"  # 以降は group と同じ（同じ値の行は同じ側に入る）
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
#  "引数":{"lines":"行の列","labels":"ラベル列（任意）","groups":"グループ列（任意）","times":"時刻列（method=time の時）","そのほか":"split_indices と同じ"},
#  "戻り値":"{train, validation, test} の行リスト"}
def make_split(lines, ratios=(0.8, 0.1, 0.1), seed=0, method="random", labels=None, groups=None, times=None):
    idx = split_indices(len(lines), ratios, seed, method, labels, groups, times)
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
