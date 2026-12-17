# 判断: 結果が空になる入力（空文字列、空白だけ、記号だけ、日本語だけ）は ValueError とする。ASCII 以外の文字は捨てる。大文字化は ASCII の A から Z だけを対象にし、Unicode の大文字小文字変換で ASCII に化ける文字を混ぜないようにする。未指定（None）や数値は暗黙変換せず TypeError とする。

import re

# 連続する「-」を探す正規表現。1 つにまとめるために使う
_RUN_OF_DASH_PATTERN = re.compile(r"-+")


# {"責務": "任意の文字列を URL などに使える ASCII の小文字スラッグにする", "処理": "型を確認し、空白と「_」を「-」に、ASCII の英数字と「-」以外を捨て、英大文字を小文字にする。連続する「-」を 1 つにまとめ、前後の「-」を除く。結果が空なら拒否する", "引数": {"text": "スラッグにする元の str。日本語や記号を含んでもよい"}, "戻り値": "ASCII の小文字・数字・「-」だけから成る str。空にはならない", "エラー": {"TypeError": "text が str でない（bool や数値、None も含む）", "ValueError": "結果が空になる（空文字列、空白だけ、記号だけ、ASCII の英数字を含まない）"}}
def neo_slug_text(text: str) -> str:
    # 型を先に確認する。数値を文字列化すると、意図しないスラッグが作られるため
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    # 1 文字ずつ見て、残す文字と区切りに変える文字を決める
    kept = []
    for ch in text:
        if ch.isspace() or ch == "_":
            # 空白（全角空白を含む）と「_」は語の区切りなので「-」にする
            kept.append("-")
        elif _is_ascii_alnum(ch) or ch == "-":
            # ASCII の英数字と「-」は残す。英大文字は小文字にする
            kept.append(_to_ascii_lower(ch))
        # それ以外（記号・日本語などの非 ASCII）は捨てる。音訳はしない
    joined = "".join(kept)
    # 区切りが重なった時は 1 つにまとめる（「a - b」を「a-b」にするため）
    collapsed = _RUN_OF_DASH_PATTERN.sub("-", joined)
    # 前後の「-」は見た目の余りなので取り除く
    slug = collapsed.strip("-")
    # 空のスラッグは URL や識別子として使えないので拒否する
    if slug == "":
        raise ValueError("スラッグにできる ASCII の英数字がありません")
    return slug


def _is_ascii_alnum(ch: str) -> bool:
    # ASCII の英小文字・英大文字・数字のどれかかを符号位置の範囲で判定する
    return ("a" <= ch <= "z") or ("A" <= ch <= "Z") or ("0" <= ch <= "9")


def _to_ascii_lower(ch: str) -> str:
    # ASCII の英大文字だけを小文字にする。str.lower は一部の記号を ASCII 文字に変えてしまうため使わない
    if "A" <= ch <= "Z":
        return chr(ord(ch) + 32)
    return ch
