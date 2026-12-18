# 判断: タイムアウト秒は 0 より大きく 3600 以下の範囲で判定する。範囲外は ValueError ではなく problems で返す。NaN と無限大は範囲以前に無効なので ValueError とする。型違い（bool を含む）は TypeError とする。
import math


# {"責務": "タイムアウト秒数が許容範囲に入るかを判定する", "処理": "秒数が 0 より大きく 3600 以下なら ok とし、範囲外なら理由を problems に入れる", "引数": {"seconds": "タイムアウト秒数（float または int）。bool は不可"}, "戻り値": "ok と problems を持つ辞書。範囲内なら ok が true で problems は空、範囲外なら ok が false で problems に理由を 1 件入れる", "エラー": {"TypeError": "seconds が数値でない、または bool", "ValueError": "seconds が NaN または無限大"}}
def neo_timeout_range_check(seconds: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(seconds, bool) or not isinstance(seconds, (int, float)):
        raise TypeError("seconds は数値で指定してください")
    # NaN と無限大は範囲の判定以前に無効な値として扱う
    if isinstance(seconds, float) and not math.isfinite(seconds):
        raise ValueError("seconds は有限な値である必要があります")
    # 0 より大きく 3600 以下の範囲を確認する
    if 0 < seconds <= 3600:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["タイムアウトは 0 秒より大きく 3600 秒以下にしてください"]}
