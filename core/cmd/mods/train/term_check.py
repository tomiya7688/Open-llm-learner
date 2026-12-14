# 表記の統一（禁止語の検査）。本文の中の禁止語を見つけ、位置と推奨語の一覧を返す。自動置換はしない。
# {"責務":{"module":"禁止語と推奨語の対から、本文中の一致位置を求める純粋な検査",
#  "処理":["対の入力を検査する","各対について大文字小文字を区別せず全ての一致を求める","重なる一致も両方返す","位置の昇順に並べて返す"],
#  "外部":"通信・保存をしない。利用者の文章は引数と戻り値の中だけで扱う"}
import re


# 禁止語と推奨語の対の入力を検査する。違反があれば ValueError を送出する。
#
# {"責務":{"function":"find_terms の入力（text と pairs）の形を検査する"},
#  "引数":{"text":"検査する本文（文字列であること）","pairs":"禁止語と推奨語の対のリスト"},
#  "戻り値":"なし（正しい時は何も返さない）",
#  "エラー":"text が文字列でない、pairs が空でないリストでない、各要素が辞書でない、ban・prefer が空でない文字列でない時は ValueError"}
def _validate(text, pairs):
    # 本文は文字列であること
    if not isinstance(text, str):
        raise ValueError("text は文字列である必要があります")
    # 対のリストは空でないリストであること
    if not isinstance(pairs, list) or len(pairs) == 0:
        raise ValueError("pairs は空でないリストである必要があります")
    for i, pair in enumerate(pairs):
        # 各要素は辞書であること
        if not isinstance(pair, dict):
            raise ValueError("pairs[%d] は辞書である必要があります" % i)
        # ban と prefer は空でない文字列であること（空の禁止語は全位置に一致してしまうため拒否する）
        for key in ("ban", "prefer"):
            value = pair.get(key)
            if not isinstance(value, str) or value == "":
                raise ValueError("pairs[%d][%r] は空でない文字列である必要があります" % (i, key))


# 本文の中から禁止語の一致を全て見つけ、位置と推奨語の一覧を返す。
#
# {"責務":{"function":"本文の中の禁止語を、位置つきで一覧にする（置換はしない）"},
#  "処理":["入力を検査する","各対の禁止語を大文字小文字を区別せず探す","先読みを使い、重なる一致も一つずつ取り出す","開始位置、終了位置の順に並べる"],
#  "引数":{"text":"検査する本文","pairs":"[{\"ban\": \"禁止語\", \"prefer\": \"推奨語\"}] の形のリスト"},
#  "戻り値":"[{\"start\": 開始位置, \"end\": 終了位置（この位置は含まない）, \"ban\": 禁止語, \"prefer\": 推奨語}] のリスト。一致が無い時は空のリスト",
#  "副作用":"なし。引数の text と pairs は変更しない",
#  "エラー":"入力の形が正しくない時は ValueError（_validate を参照）",
#  "補足":"位置は文字単位。禁止語が推奨語を含む場合（例: ら抜き）も、重なる範囲を両方返す"}
def find_terms(text, pairs):
    _validate(text, pairs)
    found = []
    for pair in pairs:
        ban = pair["ban"]
        prefer = pair["prefer"]
        # 先読み (?=...) を使うと、一致の開始を一文字ずつずらして全ての一致（重なるもの含む）を取れる
        # IGNORECASE により大文字小文字を区別しない。位置は文字単位のため置換前後のずれも起きない
        pattern = re.compile("(?=(" + re.escape(ban) + "))", re.IGNORECASE)
        for m in pattern.finditer(text):
            start = m.start(1)
            end = start + len(m.group(1))
            found.append({"start": start, "end": end, "ban": ban, "prefer": prefer})
    # 開始位置、終了位置の順に並べて、結果を決まった順序にする
    found.sort(key=lambda item: (item["start"], item["end"]))
    return found
