# 機械の資源（VRAM・RAM・GPU の有無）から階層を決め、その階層の既定の層配置と実行モードを 1 つの結果にまとめる純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリと同じフォルダの neo_resource_tier・neo_tier_defaults のみ。
# 判断: machine の必須鍵は vram_gb・ram_gb・has_gpu の 3 つとし、それ以外の鍵は無視する
# 判断: 必須鍵が 1 つでも無い時は ValueError にする（既定値で埋めない）
# 判断: 値の型と範囲の検査は classify_tier に任せ、その TypeError・ValueError をそのまま上へ送る
# 判断: config は tier・layers・mode の 3 鍵だけにする

from neo_resource_tier import classify_tier
from neo_tier_defaults import tier_defaults

REQUIRED_KEYS = ("vram_gb", "ram_gb", "has_gpu")


# {"責務":{"probe":"機械の資源から実行の階層を決め、その既定の層配置と実行モードを返す"},
#  "処理":["machine が辞書か確かめ、違えば TypeError にする","必須鍵が無ければ ValueError にする","classify_tier で階層を決める","tier_defaults で層配置と実行モードを得る","tier・layers・mode を config にまとめて返す"],
#  "引数":{"machine":"鍵 vram_gb（float）・ram_gb（float）・has_gpu（bool）を持つ辞書"},
#  "戻り値":{"tier":"階層名（cpu_only・gpu_low・gpu_mid・gpu_high のどれか）","config":"tier・layers・mode を持つ辞書"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"machine が辞書でない時、または値の型が違う時","ValueError":"必須鍵が無い時、または値が負・NaN・無限大の時"},
#  "補足":["空の辞書は必須鍵が無いので ValueError にする"]}
def probe(machine: dict) -> dict:
    # machine が辞書かを確かめる
    if not isinstance(machine, dict):
        raise TypeError("machine は辞書で指定してください")

    # 必須鍵が無ければ、どの鍵が無いかを示して止める
    missing = [key for key in REQUIRED_KEYS if key not in machine]
    if missing:
        raise ValueError("必須鍵がありません: " + ", ".join(missing))

    # 資源から階層を決める（値の検査は classify_tier が行う）
    tier = classify_tier(machine["vram_gb"], machine["ram_gb"], machine["has_gpu"])

    # 階層の既定の層配置と実行モードを取り出し、config にまとめる
    defaults = tier_defaults(tier)
    config = {"tier": tier, "layers": defaults["layers"], "mode": defaults["mode"]}
    return {"tier": tier, "config": config}
