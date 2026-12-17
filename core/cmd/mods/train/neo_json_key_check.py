# 判断: 空文字列は「空」の問題 1 件だけを返し、長さ・先頭・文字種の問題は重ねない。英小文字は ASCII の a から z だけとし、非 ASCII の英字は使えないとする。問題は複数同時に返すことがある。未指定（None）や数値は暗黙変換せず TypeError とする。

import re

# キーの最大長。仕様の「1〜40 文字」の上限
_MAX_LENGTH = 40

# 使える文字だけを含むかを確かめる正規表現。英小文字・数字・アンダースコア以外を探す
_BAD_CHAR_PATTERN = re.compile(r"[^a-z0-9_]")


# {"責務": "JSON のキーの書式が仕様に合うかを検査し、合否と問題点の一覧を返す", "処理": "型を確認し、空なら空の問題だけを返す。そうでなければ長さ、先頭文字、使える文字を個別に調べ、問題が無ければ ok を真にする", "引数": {"key": "検査する JSON のキーの str。英小文字で始まり、英小文字・数字・アンダースコアのみ、1〜40 文字"}, "戻り値": {"ok": "問題が 1 件も無ければ true、あれば false", "problems": "見つかった問題の日本語の文字列のリスト。問題が無ければ空のリスト"}, "エラー": {"TypeError": "key が str でない（bool や数値、None も含む）"}}
def neo_json_key_check(key: str) -> dict:
    # 型を先に確認する。数値の 1 を「1」として通すと、JSON のキーとしての意味が変わるため
    if not isinstance(key, str):
        raise TypeError("key は str で指定してください")
    # 空のキーは長さ・先頭・文字種の判定ができないので、空の問題だけを返す
    if key == "":
        return {"ok": False, "problems": ["空のキーは使えません"]}
    problems = []
    # 長さの上限を確かめる。下限 1 は上の空の判定で確かめ済み
    if len(key) > _MAX_LENGTH:
        problems.append(f"長さは {_MAX_LENGTH} 文字以内にしてください（現在 {len(key)} 文字）")
    # 先頭は英小文字に限る。比較は 1 文字目の符号位置で行うため、非 ASCII の文字は範囲外になる
    if not ("a" <= key[0] <= "z"):
        problems.append("英小文字で始めてください")
    # 使える文字の外を探す。改行や空白もここで見つかる
    if _BAD_CHAR_PATTERN.search(key) is not None:
        problems.append("英小文字・数字・アンダースコアのみ使えます")
    # 問題が 1 件も無い時だけ合格にする
    return {"ok": len(problems) == 0, "problems": problems}
