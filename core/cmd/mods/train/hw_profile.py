"""ハードウェア優先のプロファイル判定（Issue #158）。

純粋関数のみで構成し、I/O（ファイル・ネットワーク・デバイス照会）は行いません。
入力は RAM・VRAM・SSD 容量（GB）と CPU コア数の辞書です。
"""

import math

# 区分の境界値（GB）。tier() と storage_mode() の判定で使います。
_TIER_SMALL_LIMIT_GB = 8
_TIER_MEDIUM_LIMIT_GB = 32
_IN_MEMORY_RAM_GB = 16
_STREAMING_SSD_GB = 64

# プロファイルの数値キーと既定値（欠けている場合は 0 とみなします）。
_FLOAT_KEYS = ("ram_gb", "vram_gb", "ssd_gb")


# {"責務":"数値入力の検証","処理":["bool・非数・NaN・無限大・負数を拒否する","有効な値を float に変換して返す"],"引数":{"name":"エラー表示に使う項目名","value":"検証する値"},"戻り値":"検証済みの float","エラー":"TypeError は使わず、不正な値は ValueError を送出する"}
def _to_non_negative_float(name, value):
    # bool は int の派生型なので、数値として扱う前に拒否する
    if isinstance(value, bool):
        raise ValueError(f"{name} は数値で指定してください（真偽値は不可）: {value!r}")
    if not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数値で指定してください: {value!r}")
    number = float(value)
    if math.isnan(number) or math.isinf(number):
        raise ValueError(f"{name} は有限の数値で指定してください: {value!r}")
    if number < 0:
        raise ValueError(f"{name} は 0 以上で指定してください: {value!r}")
    return number


# {"責務":"ハードウェア辞書の検証と正規化","処理":["辞書型かを確認し、違えば TypeError とする","RAM・VRAM・SSD を検証して float に変換する","CPU コア数を検証して int に変換する","欠けたキーは 0 として補う"],"引数":{"d":"ハードウェア情報の辞書（ram_gb, vram_gb, ssd_gb, cpu_cores の任意の組み合わせ）"},"戻り値":"ram_gb, vram_gb, ssd_gb（float）と cpu_cores（int）を持つ辞書","エラー":"d が dict でなければ TypeError、値が不正なら ValueError"}
def parse_profile(d):
    if not isinstance(d, dict):
        raise TypeError(f"プロファイルは dict で指定してください: {type(d).__name__}")
    profile = {}
    for key in _FLOAT_KEYS:
        profile[key] = _to_non_negative_float(key, d.get(key, 0))
    # CPU コア数は整数として扱い、小数は切り捨てる
    profile["cpu_cores"] = int(_to_non_negative_float("cpu_cores", d.get("cpu_cores", 0)))
    return profile


# {"責務":"性能区分の判定","処理":["RAM と VRAM の大きい方を基準にする","8 未満は small、32 未満は medium、それ以上は large とする"],"引数":{"profile":"parse_profile が返した辞書"},"戻り値":"small, medium, large のいずれかの文字列","エラー":"profile に必要なキーが無い場合は KeyError"}
def tier(profile):
    # 基準は RAM と VRAM のうち大きい方（GPU 搭載時は VRAM 側が効くため）
    basis = max(profile["ram_gb"], profile["vram_gb"])
    if basis < _TIER_SMALL_LIMIT_GB:
        return "small"
    if basis < _TIER_MEDIUM_LIMIT_GB:
        return "medium"
    return "large"


# {"責務":"データの保持方式の判定","処理":["RAM が 16 GB 以上なら in_memory とする","RAM が不足し SSD が 64 GB 以上なら ssd_streaming とする","どちらも満たさなければ cpu_slow_only とする"],"引数":{"profile":"parse_profile が返した辞書"},"戻り値":"in_memory, ssd_streaming, cpu_slow_only のいずれかの文字列","エラー":"profile に必要なキーが無い場合は KeyError"}
def storage_mode(profile):
    if profile["ram_gb"] >= _IN_MEMORY_RAM_GB:
        return "in_memory"
    if profile["ssd_gb"] >= _STREAMING_SSD_GB:
        return "ssd_streaming"
    return "cpu_slow_only"


# {"責務":"プロファイルの一行説明の生成","処理":["区分と保持方式を判定する","RAM・VRAM・SSD・CPU コア数と合わせて一行にまとめる"],"引数":{"profile":"parse_profile が返した辞書"},"戻り値":"区分と保持方式を含む日本語の一行説明","エラー":"profile に必要なキーが無い場合は KeyError"}
def describe(profile):
    return (
        f"区分: {tier(profile)} / 保持方式: {storage_mode(profile)} / "
        f"RAM {profile['ram_gb']:g} GB / VRAM {profile['vram_gb']:g} GB / "
        f"SSD {profile['ssd_gb']:g} GB / CPU {profile['cpu_cores']} コア"
    )


# {"責務":"必要容量と環境の照合","処理":["必要な RAM・VRAM を検証する","RAM が不足していれば不足分を示す文を作る","VRAM が不足していれば不足分を示す文を作る","不足が無ければ空のリストを返す"],"引数":{"profile":"parse_profile が返した辞書","need_ram_gb":"必要な RAM 容量（GB）","need_vram_gb":"必要な VRAM 容量（GB）"},"戻り値":"不足ごとの日本語メッセージのリスト（足りていれば空リスト）","エラー":"需要値が不正なら ValueError、profile に必要なキーが無い場合は KeyError"}
def capacity_check(profile, need_ram_gb, need_vram_gb):
    need_ram = _to_non_negative_float("need_ram_gb", need_ram_gb)
    need_vram = _to_non_negative_float("need_vram_gb", need_vram_gb)
    messages = []
    if profile["ram_gb"] < need_ram:
        messages.append(
            f"RAM が不足しています（必要 {need_ram:g} GB、現在 {profile['ram_gb']:g} GB）"
        )
    if profile["vram_gb"] < need_vram:
        messages.append(
            f"VRAM が不足しています（必要 {need_vram:g} GB、現在 {profile['vram_gb']:g} GB）"
        )
    return messages
