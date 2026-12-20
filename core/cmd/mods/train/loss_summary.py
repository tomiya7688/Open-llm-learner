"""学習経過の損失列を要約する純粋関数を提供するモジュール。

画面・学習本体からは呼び出さず、単体で検査できる要約だけを持つ。
標準ライブラリのみに依存する。
"""

import math


# summarize_loss
# {
#   "責務": "損失の列から件数・最小値・最大値・最後の値をまとめ、学習経過の要約を作る。",
#   "処理": "各要素を検査し、数値なら有限性を確認してから min・max・last を求める。空の列は count が 0 で他は None とする。",
#   "引数": {
#     "values": "損失の列（int または float の要素）。空の列も可。"
#   },
#   "戻り値": {
#     "count": "列の要素数（int）。",
#     "min": "最小値（float）。空の列なら None。",
#     "max": "最大値（float）。空の列なら None。",
#     "last": "列の末尾の値（float）。空の列なら None。"
#   },
#   "副作用": "なし。引数の列を変更しない。",
#   "エラー": "要素が数値でない（bool を含む）場合は TypeError。要素が nan の場合は ValueError。",
#   "補足": "inf は nan ではないため受け付ける。bool は int の部分型だが、損失としては不正として扱う。"
# }
def summarize_loss(values: list[float]) -> dict:
    # 要素を先頭から検査し、不正な値は要約に入れない。
    checked: list[float] = []
    for value in values:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError("損失は数値で指定してください")
        number = float(value)
        if math.isnan(number):
            raise ValueError("損失に nan は指定できません")
        checked.append(number)

    # 空の列は要約できる値が無いため、件数 0 と None だけを返す。
    if not checked:
        return {"count": 0, "min": None, "max": None, "last": None}

    return {
        "count": len(checked),
        "min": min(checked),
        "max": max(checked),
        "last": checked[-1],
    }
