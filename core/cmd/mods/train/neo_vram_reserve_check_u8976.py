# 判断: 純粋関数。副作用なし。
import math


# {"責務": "VRAM の留保量が空き VRAM に収まるかを確認する", "処理": "両方の型と値を確認し、留保が空き以下なら ok、超えていれば problems に留保が空きを超えるを入れる", "引数": {"reserve_gb": "留保する VRAM 量（GB）。0 以上の数値", "free_gb": "空き VRAM 量（GB）。0 以上の数値"}, "戻り値": "ok（真偽値）と problems（文字列の一覧）を持つ辞書", "エラー": {"TypeError": "いずれかが数値でない（bool を含む）", "ValueError": "いずれかが負または有限でない"}}
def neo_vram_reserve_check_u8976(reserve_gb: float, free_gb: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    for name, value in (("reserve_gb", reserve_gb), ("free_gb", free_gb)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} は数値で指定してください")
    # 値の範囲を確認する
    for name, value in (("reserve_gb", reserve_gb), ("free_gb", free_gb)):
        if not math.isfinite(value):
            raise ValueError(f"{name} は有限な値である必要があります")
        if value < 0:
            raise ValueError(f"{name} は 0 以上である必要があります")
    # 留保が空きを超えたら problems に入れる（例外にはしない）
    problems = []
    if reserve_gb > free_gb:
        problems.append("留保が空きを超える")
    return {"ok": not problems, "problems": problems}
