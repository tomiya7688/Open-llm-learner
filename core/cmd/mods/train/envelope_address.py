"""封筒の宛名の行を整える純粋な関数（U4205）。

郵便番号を三桁のハイフンと四桁に整え、宛名の行の配列を返す。外部への通信はしない。
"""

# {
#   "責務": { "envelope_lines": "氏名・郵便番号・住所から、封筒に書く行の配列を作る" },
#   "処理": [
#     "氏名と住所の前後の空白を除き、空でないか確かめる",
#     "郵便番号を半角数字七桁として検証する",
#     "郵便番号を三桁-四桁の形に整える",
#     "郵便番号・住所・氏名に「様」を付けた行を順に返す"
#   ],
#   "引数": {
#     "name": "宛名の氏名。空でない文字列",
#     "postal": "郵便番号。半角数字七桁、または三桁-四桁の形",
#     "address": "住所。空でない文字列"
#   },
#   "戻り値": { "lines": "封筒に書く行（郵便番号、住所、氏名＋「様」）の文字列のlist" },
#   "エラー": {
#     "ValueError": "氏名・住所が空、郵便番号が七桁の半角数字でない、または型が文字列でない"
#   },
#   "補足": [
#     "「様」は宛名の標準的な敬称として付ける。敬称の選択は入力にないため、呼び出し側で変えられるようにはしない",
#     "郵便番号の全角数字は受け付けない"
#   ]
# }
def envelope_lines(name, postal, address):
    # 氏名・住所を文字列として検査し、前後の空白を除く
    clean_name = _non_empty_text(name, "name")
    clean_address = _non_empty_text(address, "address")
    # 郵便番号を三桁-四桁の形に整える
    formatted_postal = _format_postal(postal)
    # 郵便番号・住所・氏名の順に行を作る
    return [formatted_postal, clean_address, clean_name + " 様"]


# {
#   "責務": { "_non_empty_text": "文字列であり空でないことを確かめて、前後の空白を除いて返す" },
#   "処理": ["文字列か確かめる", "前後の空白を除く", "空でないか確かめる"],
#   "引数": {
#     "value": "検査する値",
#     "name": "エラー文に出す引数名"
#   },
#   "戻り値": { "text": "前後の空白を除いた文字列" },
#   "エラー": { "ValueError": "文字列でない、または空" },
#   "補足": []
# }
def _non_empty_text(value, name):
    # 型を確かめる
    if not isinstance(value, str):
        raise ValueError(f"{name} は文字列で指定してください")
    # 前後の空白を除き、空なら拒否する
    text = value.strip()
    if not text:
        raise ValueError(f"{name} が空です")
    return text


# {
#   "責務": { "_format_postal": "郵便番号を三桁-四桁の文字列に整えて返す" },
#   "処理": [
#     "文字列か確かめる",
#     "ハイフンを除いた部分が半角数字七桁か確かめる",
#     "三桁-四桁の形にする"
#   ],
#   "引数": { "postal": "郵便番号（七桁、または三桁-四桁）" },
#   "戻り値": { "formatted": "三桁-四桁の郵便番号の文字列" },
#   "エラー": { "ValueError": "形式が不正、または半角数字でない" },
#   "補足": ["ハイフンは一つだけ、位置は三桁目の後に限る"]
# }
def _format_postal(postal):
    # 型を確かめる
    if not isinstance(postal, str):
        raise ValueError("postal は文字列で指定してください")
    # 三桁-四桁の形ならハイフンを外し、それ以外はそのまま数字として扱う
    if len(postal) == 8 and postal[3] == "-":
        digits = postal[:3] + postal[4:]
    else:
        digits = postal
    # 半角数字七桁だけを受け付ける
    if len(digits) != 7 or not digits.isascii() or not digits.isdigit():
        raise ValueError(f"postal は七桁の半角数字で指定してください: {postal!r}")
    return f"{digits[:3]}-{digits[3:]}"
