# 判断: bool・float/int 以外は TypeError。0.0〜2.0 の外と NaN・無限大は ValueError にせず problems に入れる。int と float は同じ範囲で判定する。
import math
from typing import Dict, List, Union

TEMPERATURE_MIN = 0.0
TEMPERATURE_MAX = 2.0


# {"責務": "生成の温度が0.0〜2.0の範囲にあるかを検査する", "処理": "bool と float/int 以外を TypeError にし、NaN・無限大と範囲外を problems に記録して ok を決める", "引数": {"temperature": "温度。float または int で、0.0〜2.0 が有効範囲"}, "戻り値": "ok（bool）と problems（str のリスト）を持つ dict", "エラー": {"TypeError": "temperature が float / int 以外、または bool"}}
def check_temperature(temperature: Union[float, int]) -> Dict[str, object]:
    # 型を先に確認する（bool は int の一種だが、温度としては扱わない）
    if isinstance(temperature, bool) or not isinstance(temperature, (int, float)):
        raise TypeError("temperature は float または int で指定してください")
    problems: List[str] = _temperature_problems(temperature)
    return {"ok": not problems, "problems": problems}


# {"責務": "温度の値が使えない理由を文字列のリストにする", "処理": "有限でない値を先に判定し、有限な値は範囲の上下限と比べて問題の文を作る", "引数": {"temperature": "検査する温度（float または int）"}, "戻り値": "問題の説明文のリスト。問題がなければ空リスト", "エラー": {"TypeError": "なし（呼び出し元で型を確認済みの前提）", "ValueError": "なし"}}
def _temperature_problems(temperature: Union[float, int]) -> List[str]:
    found: List[str] = []
    # NaN と無限大は大小比較ができないため、範囲判定より先に問題にする
    if isinstance(temperature, float) and not math.isfinite(temperature):
        found.append(f"温度 {temperature} は有限な値である必要があります")
        return found
    # 下限・上限の外は、共通の範囲文で理由を示す
    if temperature < TEMPERATURE_MIN or temperature > TEMPERATURE_MAX:
        found.append(
            f"温度 {_format_value(temperature)} は "
            f"{_range_text(TEMPERATURE_MIN, TEMPERATURE_MAX)} である必要があります"
        )
    return found


# {"責務": "下限と上限を表示用の範囲文にする", "処理": "両端を小数1桁で整え、「以上」「以下」を付けた文字列を作る", "引数": {"low": "下限（float）", "high": "上限（float）"}, "戻り値": "例: 0.0 以上 2.0 以下 の形の文字列", "エラー": {"TypeError": "なし", "ValueError": "なし"}}
def _range_text(low: float, high: float) -> str:
    # 下限と上限を同じ小数桁で揃え、読みやすくする
    return f"{low:.1f} 以上 {high:.1f} 以下"


# {"責務": "検査対象の値を表示用の文字列にする", "処理": "float なら有限な値を小数の表記にし、int ならそのまま文字列にする", "引数": {"value": "表示する値（float または int）"}, "戻り値": "表示用の文字列", "エラー": {"TypeError": "なし", "ValueError": "なし"}}
def _format_value(value: Union[float, int]) -> str:
    # 整数はそのまま、小数は repr と同じ表記で出す
    return str(value)
