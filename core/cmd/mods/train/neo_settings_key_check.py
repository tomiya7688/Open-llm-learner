# 判断: 純粋関数。副作用なし。
# 第十七陣（U9084）の設定キーの形式検査。英小文字で始まり、英小文字・数字・アンダースコアだけの 1〜64 字かを確かめる。
# {"責務":{"module":"設定キーの形式を検査する"}}

import re

_KEY_PATTERN = re.compile(r"[a-z][a-z0-9_]{0,63}")


# {"責務":"設定のキーの形式を検査する","処理":["str かを確かめる","英小文字で始まり、英小文字・数字・アンダースコアの 1〜64 字か確かめる","違えば「キーの形式が違う」を入れる"],"引数":"key: 設定のキー（str）","戻り値":"{\"ok\": bool, \"problems\": [str]}","エラー":"str 以外（bool を含む）は TypeError"}
def neo_settings_key_check(key):
    # 型が違う値は TypeError で拒否する
    if type(key) is not str:
        raise TypeError("key は str で指定してください")
    # fullmatch で末尾の改行なども形式違いとして扱う
    if _KEY_PATTERN.fullmatch(key):
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["キーの形式が違う"]}
