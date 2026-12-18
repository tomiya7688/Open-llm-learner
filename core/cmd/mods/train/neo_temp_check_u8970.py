# 判断: 純粋関数。副作用なし。
import math


# {"責務": "温度が上限未満かを検査する", "処理": "摂氏の温度が 85 未満なら ok にし、85 以上なら problems に「温度が高い」を入れる", "引数": {"celsius": "摂氏の温度。int または float（bool は不可）。有限な値"}, "戻り値": "ok（bool）と problems（問題文のリスト）を持つ dict", "エラー": {"TypeError": "celsius が int または float でない（bool を含む）", "ValueError": "celsius が有限な値でない（NaN や無限大）"}}
def neo_temp_check_u8970(celsius: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(celsius, bool) or not isinstance(celsius, (int, float)):
        raise TypeError("celsius は数値で指定してください")
    # NaN や無限大は判定できないため拒否する
    if not math.isfinite(celsius):
        raise ValueError("celsius は有限な値である必要があります")
    # 上限は 85 度。85 度以上は高いとみなす
    limit = 85
    if celsius < limit:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["温度が高い"]}
