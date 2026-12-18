# 判断: 純粋関数。副作用なし。
import math

# バッチ幅 1 あたりに必要なメモリ（GB）
_GB_PER_WIDTH = 0.5


# {"責務": "バッチ幅が空きメモリに収まるかを検査する", "処理": "バッチ幅 × 0.5 GB を求め、空きメモリ以下なら ok。超えたら problems に「バッチが大きすぎる」を入れる", "引数": {"batch_width": "バッチ幅。1 以上の int", "free_gb": "空きメモリ（GB）。0 以上の有限な数"}, "戻り値": "{\"ok\": bool, \"problems\": [str] } の辞書", "エラー": {"TypeError": "batch_width が int でない、または free_gb が数値でない（bool を含む）", "ValueError": "batch_width が 1 未満、または free_gb が負または有限でない"}}
def batch_size_fit_check(batch_width: int, free_gb: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(batch_width, bool) or not isinstance(batch_width, int):
        raise TypeError("batch_width は int で指定してください")
    if isinstance(free_gb, bool) or not isinstance(free_gb, (int, float)):
        raise TypeError("free_gb は数値で指定してください")
    # 値の範囲を確認する
    if batch_width < 1:
        raise ValueError("batch_width は 1 以上である必要があります")
    if isinstance(free_gb, float) and not math.isfinite(free_gb):
        raise ValueError("free_gb は有限な値である必要があります")
    if free_gb < 0:
        raise ValueError("free_gb は 0 以上である必要があります")
    # 必要量が空きメモリ以下なら収まる
    problems = []
    if batch_width * _GB_PER_WIDTH > free_gb:
        problems.append("バッチが大きすぎる")
    return {"ok": not problems, "problems": problems}
