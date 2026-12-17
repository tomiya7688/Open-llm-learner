# 判断: 残り時間の上限は 240 時間（10 日）とする。上限を超えるのは問題として返し、例外にはしない。負と有限でない値は意味が無いため ValueError、型違い（bool を含む）は TypeError とする。
import math


# {"責務": "残り時間が長すぎないかを検査する", "処理": "残り時間が有限かつ 0 以上であることを確かめ、240 時間以下なら問題なし、超えれば「残り時間が長すぎる」を返す", "引数": {"hours": "残り時間（時間単位）。0 以上の有限な数"}, "戻り値": "ok と problems を持つ dict。問題が無ければ ok が True で problems は空", "エラー": {"TypeError": "hours が数値でない（bool を含む）", "ValueError": "hours が負または有限でない"}}
def check_eta_hours(hours: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(hours, bool) or not isinstance(hours, (int, float)):
        raise TypeError("hours は数値で指定してください")
    # 値の範囲を確認する
    if not math.isfinite(hours):
        raise ValueError("hours は有限な値である必要があります")
    if hours < 0:
        raise ValueError("hours は 0 以上である必要があります")
    # 240 時間を超えたら問題として返す
    if hours <= 240:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["残り時間が長すぎる"]}
