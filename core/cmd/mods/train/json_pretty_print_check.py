#!/usr/bin/env python3
# JSON の字下げが揃っているかを確かめる純粋な関数（構造化言語の学習前検査）。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: 空文字列と空白だけの文字列は ValueError とする
# 判断: 字下げの単位は、深さ 1 以上で字下げされた最初の行の字下げを深さで割って決める（割り切れない時は字下げ全体を単位にする）
# 判断: 字下げが一つも無い複数行の JSON は、字下げ無しの不揃いとして issues に入れる
# 判断: 1 行だけの圧縮形式の JSON は、字下げが無くても ok とする
# 判断: タブとスペースが混じる字下げは indent_style を "mixed" とする

import json

# {"責務":{"_leading":"行の先頭の空白（スペースとタブ）を取り出す"},
#  "引数":{"line":"検査する 1 行"},
#  "戻り値":"先頭の空白の文字列（無ければ空文字列）"}
def _leading(line):
    return line[: len(line) - len(line.lstrip(" \t"))]


# {"責務":{"_scan_depths":"各行の先頭時点の括弧の深さと、行頭が閉じ括弧かを求める"},
#  "処理":["行ごとに、空行は None とする","行頭の文字が閉じ括弧なら、深さを 1 つ外側として記録する","文字列の中の括弧は数えないで、行の括弧で深さを増減する"],
#  "引数":{"lines":"改行で分けた行の列（末尾の \\r は除いておく）"},
#  "戻り値":"行ごとに (期待する深さ, 行頭が閉じ括弧か) の組、空行は None の列",
#  "補足":["JSON の文字列は改行を含まないので、行ごとに文字列の状態を持ち越さない"]}
def _scan_depths(lines):
    result = []
    depth = 0
    for line in lines:
        stripped = line.lstrip(" \t")
        if stripped == "":
            result.append(None)
            continue
        # 行頭が閉じ括弧の行は、括弧を閉じた後の深さで字下げされる
        closes_first = stripped[0] in "]}"
        result.append((depth - 1 if closes_first else depth, closes_first))

        # 行の中の括弧で深さを更新する（文字列の中は読み飛ばす）
        in_str = False
        i = 0
        while i < len(line):
            ch = line[i]
            if in_str:
                if ch == "\\":
                    i += 2
                    continue
                if ch == '"':
                    in_str = False
            elif ch == '"':
                in_str = True
            elif ch in "[{":
                depth += 1
            elif ch in "]}":
                depth -= 1
            i += 1
    return result


# {"責務":{"_find_unit":"字下げの 1 段分の文字列を決める"},
#  "処理":["深さ 1 以上で字下げされた最初の行を探し、字下げを深さで割った文字列を単位にする","無ければ、字下げされた最初の行の字下げ全体を単位にする","字下げの行が一つも無ければ None を返す"],
#  "引数":{"lines":"行の列","depths":"_scan_depths の結果"},
#  "戻り値":"字下げの 1 段分の文字列（決められなければ None）"}
def _find_unit(lines, depths):
    for line, info in zip(lines, depths):
        if info is None:
            continue
        ws = _leading(line)
        depth = info[0]
        if ws and depth > 0 and len(ws) % depth == 0:
            return ws[: len(ws) // depth]
    for line in lines:
        ws = _leading(line)
        if ws:
            return ws
    return None


# {"責務":{"_style_of":"字下げの単位から字下げの種類を決める"},
#  "引数":{"unit":"字下げの 1 段分の文字列（無ければ None）"},
#  "戻り値":"\"space\"、\"tab\"、\"mixed\"、または None"}
def _style_of(unit):
    if unit is None:
        return None
    has_tab = "\t" in unit
    has_space = " " in unit
    if has_tab and has_space:
        return "mixed"
    return "tab" if has_tab else "space"


# {"責務":{"json_pretty_print_check":"JSON の字下げが、括弧の深さに合っているかを確かめる"},
#  "処理":["文字列か、空でないかを確かめる","json.loads で JSON として正しいかを確かめる","行ごとに、括弧の深さから期待する字下げを求める","実際の字下げが期待と違う行を issues に入れる"],
#  "引数":{"text":"検査する JSON の文字列"},
#  "戻り値":{"ok":"不揃いが無ければ true","indent_style":"\"space\"、\"tab\"、\"mixed\"、字下げ無しなら None","issues":"不揃いの行の列（行は 1 始まり、期待と実際を持つ）"},
#  "エラー":{"TypeError":"text が文字列でない時","ValueError":"text が空の時、または JSON として不正な時"},
#  "補足":["空の期待値 None は、字下げの単位が決まらないのに深さが 1 以上の行を表す"]}
def json_pretty_print_check(text):
    if not isinstance(text, str):
        raise TypeError("text は文字列で指定してください")
    if text.strip() == "":
        raise ValueError("text は空でない文字列で指定してください")
    try:
        json.loads(text)
    except ValueError as e:
        raise ValueError("不正な JSON です: " + str(e)) from e

    lines = [line.rstrip("\r") for line in text.split("\n")]
    depths = _scan_depths(lines)
    unit = _find_unit(lines, depths)

    # 行ごとに、期待する字下げと実際の字下げを比べる
    issues = []
    for idx, (line, info) in enumerate(zip(lines, depths), start=1):
        if info is None:
            continue
        depth = info[0]
        actual = _leading(line)
        if unit is None:
            expected = "" if depth == 0 else None
        else:
            expected = unit * depth
        if expected != actual:
            issues.append({"行": idx, "期待": expected, "実際": actual})

    return {"ok": not issues, "indent_style": _style_of(unit), "issues": issues}
