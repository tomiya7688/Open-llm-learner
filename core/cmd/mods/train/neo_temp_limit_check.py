# 判断: 温度と上限は int か float の有限な数だけを受け付ける。上限を超えたときだけ過熱とし、上限ちょうどは問題にしない。bool は数値として扱わない。
import math


# {"責務": "温度が上限を超えて過熱していないかを判定する", "処理": "温度と上限の型と有限性を確かめ、温度が上限より大きければ problems に「過熱」を入れて ok を False にする", "引数": {"temp": "現在の温度。有限な int または float", "limit": "温度の上限。有限な int または float"}, "戻り値": "ok（bool）と problems（list の文字列）を持つ辞書", "エラー": {"TypeError": "temp または limit が数値でない（bool を含む）", "ValueError": "temp または limit が有限でない"}}
def neo_temp_limit_check(temp: float, limit: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(temp, bool) or not isinstance(temp, (int, float)):
        raise TypeError("temp は数値で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, (int, float)):
        raise TypeError("limit は数値で指定してください")
    # 値が有限であることを確認する
    if not math.isfinite(temp) or not math.isfinite(limit):
        raise ValueError("temp と limit は有限な値である必要があります")
    # 上限を超えた場合だけ過熱として記録する（ちょうどは超えていない）
    problems = []
    if temp > limit:
        problems.append("過熱")
    return {"ok": len(problems) == 0, "problems": problems}
