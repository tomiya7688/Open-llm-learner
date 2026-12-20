# 言語コードの検査（R15）。言語コードの文字列が「言語（2〜3 文字の小文字）」と任意の「-地域などの部分（2〜8 文字の英数字）」の形かを確かめる。標準ライブラリだけで動く。

import re

# 言語コードの形の正規表現（設計書 R15 の定義どおり）
_LANG_CODE = re.compile(r"[a-z]{2,3}(-[A-Za-z0-9]{2,8})?")


# {"責務":{"check_lang_code":"言語コードの文字列が正しい形かを True または False で返す"},
#  "処理":["引数が str かを確かめ、str でなければ TypeError とする","正規表現で全体が一致するかを確かめる","一致すれば True、しなければ False を返す"],
#  "引数":{"code":"確かめる言語コードの文字列（例: ja, en-US）"},
#  "戻り値":{"型":"bool","値":"形が正しければ True、そうでなければ False"},
#  "副作用":{},
#  "エラー":{"TypeError":"code が str でない時"}}
def check_lang_code(code: str) -> bool:
    # 文字列以外は形を確かめられないため、型の誤りとして扱う
    if not isinstance(code, str):
        raise TypeError("code は str である必要があります")
    # 末尾の改行を許さないよう fullmatch で全体一致を確かめる（^...$ と同じ意味）
    return _LANG_CODE.fullmatch(code) is not None
