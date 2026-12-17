# 判断: 境界は float に限り、下限 ≤ 上限でなければ ValueError とする。値は float または int（bool は不可）。値の NaN は problems に入れ、境界の NaN は大小が比べられないので ValueError とする。
import math


# {"責務": "数値が下限以上・上限以下に収まるかを検査する", "処理": "型を確認し、境界の NaN と下限 ≤ 上限を先に確かめ、NaN・範囲外の値を problems に入れて ok を決める", "引数": {"value": "検査する float または int（bool は不可）", "low": "下限の float（この値を含む）", "high": "上限の float（この値を含む）。low 以上であること"}, "戻り値": "{\"ok\": 問題が無ければ True, \"problems\": 問題の説明文の list}", "エラー": {"TypeError": "low・high が float でない、または value が int・float 以外（bool を含む）", "ValueError": "low または high が NaN、または low が high より大きい"}}
def float_range_check(value: float, low: float, high: float) -> dict:
    # 境界は float に限る。int の境界は取り違えの元になりやすいので、仕様どおり拒否する
    if isinstance(low, bool) or not isinstance(low, float):
        raise TypeError("low は float で指定してください")
    if isinstance(high, bool) or not isinstance(high, float):
        raise TypeError("high は float で指定してください")
    # 検査対象の値は float と int を受け付ける。bool は数値として扱わない
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("value は float または int で指定してください")
    # 境界が NaN だと大小比較が全て False になり、範囲の意味が無くなるため呼び出しの誤りとする
    if math.isnan(low) or math.isnan(high):
        raise ValueError("low と high に NaN は指定できません")
    # 範囲が空になる指定（low > high）も、検査が成り立たないので拒否する
    if low > high:
        raise ValueError("low は high 以下である必要があります")
    problems = _collect_problems(value, low, high)
    return {"ok": not problems, "problems": problems}


# 内部用: 値が範囲に入らない理由を説明文の list にする。範囲内なら空の list
def _collect_problems(value, low: float, high: float) -> list:
    # NaN は比較が常に False になり、範囲内と誤判定するので、比較より前に問題として扱う
    if isinstance(value, float) and math.isnan(value):
        return ["value が NaN です"]
    # 下限は含むので、未満の時だけ問題にする
    if value < low:
        return [f"value {value} は下限 {low} 未満です"]
    # 上限も含むので、超過の時だけ問題にする
    if value > high:
        return [f"value {value} は上限 {high} を超えています"]
    return []
