# 判断: 区切りは空白を入れず、非ASCII文字はそのまま出し、キーは並べ替えて、NaN と Infinity は拒否する。

import json


# {
#   "責務": { "json_canonical_text": "JSON の値を、キーを並べ替えた一つの形の文字列にする" },
#   "処理": [
#     "キーを並べ替え、区切りを詰め、非ASCII文字をそのまま出して JSON 文字列にする",
#     "NaN と Infinity は ValueError にする",
#     "JSON にできない型は TypeError にする"
#   ],
#   "引数": { "value": "JSON として扱う値（dict・list・str・int・float・bool・None）" },
#   "戻り値": { "result": "{ \"text\": 正規の JSON 文字列 } の辞書" },
#   "エラー": {
#     "ValueError": "NaN や Infinity を含む",
#     "TypeError": "JSON にできない型を含む、またはキーの型が混ざって並べ替えられない"
#   },
#   "補足": ["同じ内容の値は、同じ文字列になる"]
# }
def json_canonical_text(value):
    # sort_keys でキーを並べ、区切りを詰めて一つの形にする
    text = json.dumps(
        value,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
        allow_nan=False,
    )
    return {"text": text}
