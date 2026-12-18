# 判断: VRAM の量は GB の数値（int または float）のみ受け付け、bool は数値として扱わない。負または有限でない値は ValueError とする。予約が空きを超えた場合は例外にせず problems に入れる。
import math


# {"責務": "VRAM の予約量が空き容量に収まるかを確認する", "処理": "両方の型と値を確認し、予約量が空き容量以下なら ok、超えていれば problems に予約が空きを超えるを入れる", "引数": {"reserve_gb": "予約する VRAM 量（GB）。0 以上の数値", "free_gb": "空き VRAM 量（GB）。0 以上の数値"}, "戻り値": "{\"ok\": 予約が空き以下なら True, \"problems\": 問題の一覧}", "エラー": {"TypeError": "いずれかが数値でない（bool を含む）", "ValueError": "いずれかが負または有限でない"}}
def neo_vram_reserve_check(reserve_gb: float, free_gb: float) -> dict:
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
    # 予約が空きを超えたら problems に入れる
    problems = []
    if reserve_gb > free_gb:
        problems.append("予約が空きを超える")
    return {"ok": not problems, "problems": problems}
