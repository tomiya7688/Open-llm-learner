# 判断: 純粋関数。副作用なし。

# 書き出しの名前に使えない禁止文字（/ \ : * ? " < > |）
_FORBIDDEN_CHARS = '/\\:*?"<>|'


# {"責務":"書き出しの名前が空でなく、禁止文字を含まないかを確かめ、問題の一覧を返す","処理":"型を確かめ、空なら問題に入れ、禁止文字が含まれていれば見つかった文字を problems に入れる","引数":"name は書き出しの名前（str）","戻り値":"{ok: 真偽, problems: 文字列の一覧} の辞書。空でなく禁止文字を含まなければ ok が真","エラー":"型が違う時は TypeError"}
def neo_chat_export_name_check(name):
    if not isinstance(name, str):
        raise TypeError("name は文字列で指定してください")
    problems = []
    # 空白だけの名前も空として扱う
    if name.strip() == "":
        problems.append("名前は空でない必要があります")
    # 禁止文字は、名前に含まれるものを重複なしで順に並べる
    found = [char for char in _FORBIDDEN_CHARS if char in name]
    if found:
        problems.append("名前に使えない文字が含まれています: " + " ".join(found))
    return {"ok": not problems, "problems": problems}
