# 判断: 数字は ASCII の 8 桁のみ、接頭辞は小文字の step- のみ受け付け、前後の空白や余分な文字は形違いとして ValueError にする。
"""チェックポイント名から歩数を取り出す純粋関数。"""

import re

# step-00000100 の形（全体一致させる）
_NAME_PATTERN = re.compile(r"step-([0-9]{8})")


# {
#   "責務": "チェックポイント名 step-00000100 の形から歩数の整数を取り出す",
#   "処理": "名前全体が step- と 8 桁の ASCII 数字の形に一致するかを検査し、数字部分を int に変換する",
#   "引数": {
#     "name": "チェックポイント名（str）"
#   },
#   "戻り値": "歩数（int、0 以上。例: step-00000100 なら 100）",
#   "エラー": {
#     "TypeError": "name が str でない（bool などを含む）",
#     "ValueError": "形が違う（8 桁の数字でない、step- で始まらない、前後に余分な文字がある）"
#   }
# }
def step_from_name(name: str) -> int:
    # 型を先に検査する
    if not isinstance(name, str):
        raise TypeError("name は str である必要があります")

    # 全体一致で形を検査する
    match = _NAME_PATTERN.fullmatch(name)
    if match is None:
        raise ValueError(f"名前の形が違います: {name!r}")
    return int(match.group(1))
