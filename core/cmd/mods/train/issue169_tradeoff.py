"""Issue #169 の再計算・事前計算・キャッシュ・外部メモリの取捨選択を行う純粋関数の集まりです。

標準ライブラリだけを使い、学習の状態や外部資源には触れません。
戦略は「keep（RAM に保持）」「recompute（再計算）」「external（外部メモリへ退避）」の三つです。
"""

import math

# 戦略名の一覧です。順に keep・recompute・external を表します。
STRATEGIES = ("keep", "recompute", "external")


# {"責務": "数値の引数が有限かつ 0 以上の実数であることを確かめる", "処理": ["bool を拒否する", "実数に変換できるかを確かめる", "有限かつ 0 以上かを確かめる"], "引数": {"name": "引数の名前（エラー文に使う）", "value": "検査する値"}, "戻り値": "float に変換した値", "副作用": "なし", "エラー": "bool・非数・無限大・負の値のとき ValueError（日本語）"}
def _check_non_negative(name, value):
    # bool は整数の部分クラスなので、数値として扱う前に拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数値で指定してください")
    number = float(value)
    # 無限大や NaN は計算結果を壊すので拒否する
    if not math.isfinite(number):
        raise ValueError(f"{name} は有限の数で指定してください")
    if number < 0:
        raise ValueError(f"{name} は 0 以上で指定してください")
    return number


# {"責務": "整数の引数が指定の範囲にあることを確かめる", "処理": ["bool を拒否する", "int であることを確かめる", "下限以上かを確かめる"], "引数": {"name": "引数の名前（エラー文に使う）", "value": "検査する値", "minimum": "許す最小値"}, "戻り値": "int の値", "副作用": "なし", "エラー": "bool・非整数・下限未満のとき ValueError（日本語）"}
def _check_int(name, value, minimum):
    # bool は int として通ってしまうため、先に拒否する
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} は整数で指定してください")
    if value < minimum:
        raise ValueError(f"{name} は {minimum} 以上で指定してください")
    return value


# {"責務": "戦略名が三つのうちのどれかであることを確かめる", "処理": ["文字列であることを確かめる", "STRATEGIES に含まれるかを確かめる"], "引数": {"strategy": "検査する戦略名"}, "戻り値": "なし", "副作用": "なし", "エラー": "未知の戦略名のとき ValueError（日本語）"}
def _check_strategy(strategy):
    # 文字列でない値や未知の名前は、計算に入る前に拒否する
    if not isinstance(strategy, str) or strategy not in STRATEGIES:
        raise ValueError("strategy は keep・recompute・external のいずれかで指定してください")


# {"責務": "必要なバイト数と RAM 予算から、保持・再計算・外部退避のどれを使うかを選ぶ", "処理": ["各数値を検査する", "必要量が RAM 予算以下なら keep を返す", "再計算の単価が外部の単価以下なら recompute を返す", "それ以外は external を返す"], "引数": {"bytes_needed": "必要なバイト数", "ram_budget_bytes": "RAM に置ける上限のバイト数", "recompute_seconds_per_byte": "1 バイトあたりの再計算秒数", "disk_seconds_per_byte": "1 バイトあたりの外部メモリの読み書き秒数"}, "戻り値": "keep・recompute・external のいずれか", "副作用": "なし", "エラー": "数値が不正なとき ValueError（日本語）"}
def choose_strategy(bytes_needed, ram_budget_bytes, recompute_seconds_per_byte, disk_seconds_per_byte):
    # 四つの引数をすべて検査し、不正な値は計算前に止める
    needed = _check_non_negative("bytes_needed", bytes_needed)
    budget = _check_non_negative("ram_budget_bytes", ram_budget_bytes)
    recompute_rate = _check_non_negative("recompute_seconds_per_byte", recompute_seconds_per_byte)
    disk_rate = _check_non_negative("disk_seconds_per_byte", disk_seconds_per_byte)
    # RAM に収まるなら何もせず保持する
    if needed <= budget:
        return "keep"
    # RAM に収まらない場合は、再計算が外部より速ければ再計算を選ぶ
    if recompute_rate <= disk_rate:
        return "recompute"
    return "external"


# {"責務": "選んだ戦略で必要になる時間の合計秒数を求める", "処理": ["戦略名と数値を検査する", "keep は 0 秒とする", "recompute は必要量に再計算の単価を掛ける", "external は必要量に外部の単価を掛ける"], "引数": {"strategy": "keep・recompute・external のいずれか", "bytes_needed": "必要なバイト数", "recompute_seconds_per_byte": "1 バイトあたりの再計算秒数", "disk_seconds_per_byte": "1 バイトあたりの外部メモリの読み書き秒数"}, "戻り値": "合計秒数（float）", "副作用": "なし", "エラー": "戦略名や数値が不正なとき ValueError（日本語）"}
def total_seconds(strategy, bytes_needed, recompute_seconds_per_byte, disk_seconds_per_byte):
    # 戦略名と数値を先に検査する
    _check_strategy(strategy)
    needed = _check_non_negative("bytes_needed", bytes_needed)
    recompute_rate = _check_non_negative("recompute_seconds_per_byte", recompute_seconds_per_byte)
    disk_rate = _check_non_negative("disk_seconds_per_byte", disk_seconds_per_byte)
    # keep は RAM 上に既にあるので追加の時間はかからない
    if strategy == "keep":
        return 0.0
    if strategy == "recompute":
        return float(needed * recompute_rate)
    return float(needed * disk_rate)


# {"責務": "キャッシュの命中率を小数第 4 位で丸めて求める", "処理": ["hits と lookups が整数で範囲内かを確かめる", "hits を lookups で割る", "小数第 4 位で丸める"], "引数": {"hits": "命中した回数", "lookups": "参照した回数（1 以上）"}, "戻り値": "命中率（0 以上 1 以下の float）", "副作用": "なし", "エラー": "整数でない・範囲外のとき ValueError（日本語）"}
def cache_hit_rate(hits, lookups):
    # 参照回数は 1 以上でなければ割れないので先に検査する
    total = _check_int("lookups", lookups, 1)
    hit_count = _check_int("hits", hits, 0)
    if hit_count > total:
        raise ValueError("hits は lookups 以下で指定してください")
    return round(hit_count / total, 4)


# {"責務": "RAM 保持と外部退避の境目となるバイト数を求める", "処理": ["各数値を検査する", "再計算の単価が外部の単価以下、または外部の単価が 0 なら None を返す", "外部退避の固定費（overhead）を、再計算と外部の単価差で割った量を求める", "RAM 予算未満は keep 固定のため、予算との大きい方を返す"], "引数": {"ram_budget_bytes": "RAM に置ける上限のバイト数", "recompute_seconds_per_byte": "1 バイトあたりの再計算秒数", "disk_seconds_per_byte": "1 バイトあたりの外部メモリの読み書き秒数", "overhead_seconds": "外部から 1 回読み込むごとの固定秒数"}, "戻り値": "境目のバイト数（float）、求められない場合は None", "副作用": "なし", "エラー": "数値が不正なとき ValueError（日本語）"}
def break_even_bytes(ram_budget_bytes, recompute_seconds_per_byte, disk_seconds_per_byte, overhead_seconds):
    # 四つの数値をすべて検査する
    budget = _check_non_negative("ram_budget_bytes", ram_budget_bytes)
    recompute_rate = _check_non_negative("recompute_seconds_per_byte", recompute_seconds_per_byte)
    disk_rate = _check_non_negative("disk_seconds_per_byte", disk_seconds_per_byte)
    overhead = _check_non_negative("overhead_seconds", overhead_seconds)
    # 外部の単価が 0 のときや、再計算の方が速いときは境目が存在しない
    if disk_rate == 0 or recompute_rate <= disk_rate:
        return None
    # 再計算の総時間と「固定費＋外部の総時間」が等しくなる量を求める
    crossover = overhead / (recompute_rate - disk_rate)
    # RAM 予算未満は keep 固定なので、予算より小さい境目は意味を持たない
    return float(max(budget, crossover))
