#!/usr/bin/env python3
# Markdown の表の検査（U3107）: 区切り行の列数と各行の列数を比べ、食い違う行を行番号つきで返す純粋な関数。外部への通信はしない。標準ライブラリのみ。
# 判断: markdown_table_check は表ごとの行数と列数を返す（設計書 3 の表の検査）。表の見つけ方は check_markdown_tables と同じ基準にする
# {"責務":{"check_markdown_tables":"Markdown の表の列数の食い違いを見つける"},
#  "処理":["「|」を含む行が連続し、二行目が区切り行の区間を表とみなす","ヘッダー行の列数を基準にして、後続の「|」行の列数を比べる","コードブロックの中は読まない"],
#  "引数":{"markdown":"Markdown の文字列"},
#  "戻り値":"食い違った行の一覧（line は 1 始まり、expected は基準の列数、actual は実際の列数）",
#  "エラー":"markdown が文字列でないときは ValueError"}


# {"責務":{"_is_fence":"コードブロックの区切り（``` で始まる行）かを判定する"},
#  "引数":{"line":"判定する行"},"戻り値":"区切りなら True"}
def _is_fence(line):
    # 前後の空白を除いたうえで ``` で始まるかを見る
    return line.strip().startswith("```")


# {"責務":{"_is_separator":"区切り行（「|」「-」「:」「空白」だけで、「-」を一つ以上含む行）かを判定する"},
#  "引数":{"line":"判定する行"},"戻り値":"区切り行なら True"}
def _is_separator(line):
    s = line.strip()
    # 「-」が無い行（空の行を含む）は区切り行としない
    if "-" not in s:
        return False
    return all(c in "|-:" or c.isspace() for c in s)


# {"責務":{"_column_count":"行の列数を数える（前後の空白と先頭・末尾の「|」を除き、「|」で分けた個数）"},
#  "引数":{"line":"列数を数える行"},"戻り値":"列数（int）"}
def _column_count(line):
    s = line.strip()
    # 先頭と末尾の「|」は区切りの外として無視する
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return s.count("|") + 1


# {"責務":{"check_markdown_tables":"Markdown の表の列数の食い違いを見つける"},
#  "処理":["文字列か確かめる","行を先頭から順に見て、コードブロックの外で「|」行＋区切り行の区間を表とする","ヘッダーの列数を基準に、区切り行の後の「|」行の列数を比べる","食い違う行を行番号つきで集める"],
#  "引数":{"markdown":"Markdown の文字列"},
#  "戻り値":[{"line":"行番号（1 始まり）","expected":"ヘッダーの列数","actual":"その行の列数"}],
#  "エラー":"markdown が文字列でないときは ValueError",
#  "補足":"区切り行自体の列数は検査しない。表の終わりは「|」を含まない行かコードブロックの区切り"}
def check_markdown_tables(markdown):
    if not isinstance(markdown, str):
        raise ValueError("markdown は文字列で指定してください")

    lines = markdown.splitlines()
    n = len(lines)
    problems = []
    in_code = False
    i = 0
    while i < n:
        line = lines[i]

        # コードブロックの中は読まず、区切りの出入りだけを追う
        if _is_fence(line):
            in_code = not in_code
            i += 1
            continue
        if in_code:
            i += 1
            continue

        # 表の始まりは「|」を含む行で、二行目が「|」を含む区切り行であること
        if "|" not in line or i + 1 >= n:
            i += 1
            continue
        nxt = lines[i + 1]
        if _is_fence(nxt) or "|" not in nxt or not _is_separator(nxt):
            i += 1
            continue

        # ヘッダーの列数を基準に、区切り行の後の「|」行を比べる
        expected = _column_count(line)
        j = i + 2
        while j < n and "|" in lines[j] and not _is_fence(lines[j]):
            actual = _column_count(lines[j])
            if actual != expected:
                problems.append({"line": j + 1, "expected": expected, "actual": actual})
            j += 1
        i = j

    return problems


# {"責務":{"markdown_table_check":"Markdown の表ごとに行数と列数を数え、列数の食い違う行があるかを判定する"},
#  "処理":["文字列か確かめる","行を先頭から順に見て、コードブロックの外で「|」行＋区切り行の区間を表とする","ヘッダーの列数を表の列数とし、後続の「|」行の列数と比べる","表ごとに、データ行の数と食い違う行を記録する","表が一つも無ければ表なしとする"],
#  "引数":{"text":"Markdown の文字列"},
#  "戻り値":{"判定":"一致・不一致・表なしのいずれか","表数":"見つけた表の数","表":"表ごとの開始行（1 始まり）・行数（データ行の数）・列数・不一致の一覧","理由":"判定の理由の文言"},
#  "エラー":"text が文字列でないときは ValueError",
#  "補足":["ヘッダー行と区切り行は行数に入れない","不一致の行は行番号（1 始まり）と実際の列数を持つ"]}
def markdown_table_check(text):
    if not isinstance(text, str):
        raise ValueError("text は文字列で指定してください")

    lines = text.splitlines()
    n = len(lines)
    tables = []
    in_code = False
    i = 0
    while i < n:
        line = lines[i]

        # コードブロックの中は読まず、区切りの出入りだけを追う
        if _is_fence(line):
            in_code = not in_code
            i += 1
            continue
        if in_code:
            i += 1
            continue

        # 表の始まりは「|」を含む行で、二行目が区切り行であること
        if "|" not in line or i + 1 >= n:
            i += 1
            continue
        nxt = lines[i + 1]
        if _is_fence(nxt) or "|" not in nxt or not _is_separator(nxt):
            i += 1
            continue

        # ヘッダーの列数を表の列数とし、データ行を比べる
        expected = _column_count(line)
        mismatches = []
        rows = 0
        j = i + 2
        while j < n and "|" in lines[j] and not _is_fence(lines[j]):
            actual = _column_count(lines[j])
            rows += 1
            if actual != expected:
                mismatches.append({"行": j + 1, "列数": actual})
            j += 1
        tables.append({"開始行": i + 1, "行数": rows, "列数": expected, "不一致": mismatches})
        i = j

    if not tables:
        return {"判定": "表なし", "表数": 0, "表": [], "理由": "表が無い"}
    if any(t["不一致"] for t in tables):
        return {"判定": "不一致", "表数": len(tables), "表": tables, "理由": "列数の違うデータ行がある"}
    return {"判定": "一致", "表数": len(tables), "表": tables, "理由": "全ての表の列数が揃っている"}
