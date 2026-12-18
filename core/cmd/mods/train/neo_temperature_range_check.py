# 判断: 生成の温度は有限な数を受け付け、0.0 より大きく 2.0 以下なら ok とする。境界の 0.0 は範囲外、2.0 は許容する。型違い（bool を含む）は TypeError、非有限な値は ValueError とする。
import math


# {"責務": "生成の温度が許容範囲にあるかを検査する", "処理": "temperature が 0.0 より大きく 2.0 以下なら ok を返し、それ以外は problems に「温度の範囲外」を入れて返す", "引数": {"temperature": "生成の温度。有限な数"}, "戻り値": "{\"ok\": 真偽値, \"problems\": 問題の文字列のリスト}", "エラー": {"TypeError": "temperature が数値でない（bool を含む）", "ValueError": "temperature が有限でない"}}
def neo_temperature_range_check(temperature: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(temperature, bool) or not isinstance(temperature, (int, float)):
        raise TypeError("temperature は数値で指定してください")
    # 値が有限であることを確認する
    if not math.isfinite(temperature):
        raise ValueError("temperature は有限な値である必要があります")
    # 0.0 より大きく 2.0 以下を許容する
    if 0.0 < temperature <= 2.0:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["温度の範囲外"]}
