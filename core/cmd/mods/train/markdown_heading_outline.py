#!/usr/bin/env python3
# Markdown の見出し（#）の階層一覧と、階層が飛んでいる箇所を返す純粋な関数（構造化言語の学習前検査）。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: 見出しは行頭の # 1〜6 個と、その後ろが空白か行末のものとする（ATX 形式のみ）
# 判断: コードフェンス（``` または ~~~）の中の行は見出しとみなさない
# 判断: 階層が飛ぶとは、直前の見出しより 2 段以上深くなることとする。先頭の見出しは比べる相手が無いので対象外
# 判断: 見出しの文字は前後の空白を除いたものとし、末尾の閉じ # は除かない

import re

_HEADING = re.compile(r"^(#{1,6})(?=[ \t]|$)[ \t]*(.*?)[ \t]*$")
_FENCE = re.compile(r"^[ ]{0,3}(`{3,}|~{3,})")


# {"責務":{"markdown_heading_outline":"見出しの階層を行ごとに集め、直前より 2 段以上深い見出しを飛びとして返す"},
#  "処理":["文字列か、空でないかを確かめる","行を順に読み、コードフェンスの中は読み飛ばす","見出しの行は階層と文字を記録する","直前の見出しより 2 段以上深い見出しを飛びに記録する"],
#  "引数":{"text":"検査する Markdown の文字列"},
#  "戻り値":{"outline":"見出しの列（行は 1 始まり、階層、見出しの文字）","skipped":"階層が飛んでいる箇所の列（行、前の階層、階層）"},
#  "エラー":{"TypeError":"text が文字列でない時","ValueError":"text が空の時"},
#  "補足":["見出しが一つも無い文字列は、outline も skipped も空とする"]}
def markdown_heading_outline(text):
    if not isinstance(text, str):
        raise TypeError("text は文字列で指定してください")
    if text.strip() == "":
        raise ValueError("text は空でない文字列で指定してください")

    outline = []
    skipped = []
    in_fence = False
    fence_mark = None
    for idx, line in enumerate(text.split("\n"), start=1):
        line = line.rstrip("\r")

        # コードフェンスの開始と終了を追い、中の行は見出しとして扱わない
        fence = _FENCE.match(line)
        if fence:
            mark = fence.group(1)[0]
            if not in_fence:
                in_fence = True
                fence_mark = mark
            elif mark == fence_mark:
                in_fence = False
            continue
        if in_fence:
            continue

        m = _HEADING.match(line)
        if not m:
            continue
        level = len(m.group(1))
        title = m.group(2)
        # 直前の見出しより 2 段以上深ければ、階層が飛んでいる
        if outline and level > outline[-1]["階層"] + 1:
            skipped.append({"行": idx, "前の階層": outline[-1]["階層"], "階層": level})
        outline.append({"行": idx, "階層": level, "見出し": title})

    return {"outline": outline, "skipped": skipped}
