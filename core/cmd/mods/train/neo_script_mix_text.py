# 判断: 文字種の判定は正規表現の範囲指定で行い、表示順は「ひらがな、カタカナ、漢字、英数」に固定する。英数は ASCII の英字と数字だけを対象にする。
import re


# 文字種の名前と、その文字種に当たる正規表現（表示順に並べる）
_SCRIPT_PATTERNS = (
    ("ひらがな", re.compile("[\u3041-\u309f]")),
    ("カタカナ", re.compile("[\u30a1-\u30fa\u30fc-\u30ff]")),
    ("漢字", re.compile("[\u3400-\u4dbf\u4e00-\u9fff]")),
    ("英数", re.compile("[A-Za-z0-9]")),
)


# {"責務": "文字列に含まれる文字種の名前を「、」で連ねた一行を返す", "処理": "ひらがな・カタカナ・漢字・英数の順に含有を調べ、含まれる文字種の名前を「、」で連ねる。1 つも無ければ「なし」", "引数": {"text": "調べる文字列（str）"}, "戻り値": "含まれる文字種の名前を「、」で連ねた文字列。文字種が無ければ「なし」", "エラー": {"TypeError": "text が str でない"}}
def script_mix_text(text: str) -> str:
    # 型を先に確認する
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    # 含まれる文字種を表示順に集める
    found = [name for name, pattern in _SCRIPT_PATTERNS if pattern.search(text)]
    # 1 つも無ければ「なし」にする
    if not found:
        return "なし"
    return "、".join(found)
