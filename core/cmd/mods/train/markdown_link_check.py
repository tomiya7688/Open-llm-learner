#!/usr/bin/env python3
# Markdown のリンク [label](target) で target が空のものを列挙する純粋な関数（構造化言語の学習前検査）。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: 画像の記法 ![alt]() もリンクの記法として対象に含める（括弧の中の形が同じため）
# 判断: target は前後の空白を除き、題名（"title"）より前の最初の語とする。空白だけの target は空とみなす
# 判断: 列挙する値は一致した記法の全文（例: "[label]()"）とする
# 判断: 1 行をまたぐリンクは対象外とする（ラベルと target は同じ行に書かれているものだけ読む）

import re


# 角括弧のラベルと丸括弧の中身を 1 行の中で読む正規表現
_LINK_PATTERN = re.compile(r"\[([^\]\n]*)\]\(([^)\n]*)\)")


# {"責務":{"markdown_link_check":"Markdown のリンクを読み、target が空のものを列挙する"},
#  "処理":["文字列か、空でないかを確かめる","すべてのリンクの記法を順に読む","丸括弧の中の target を前後の空白を除いて取り出す","target が空の記法を列挙する"],
#  "引数":{"text":"検査する Markdown の文字列"},
#  "戻り値":{"ok":"空の target が一つも無ければ真","empty_targets":"target が空のリンクの記法の全文の列"},
#  "副作用":"なし",
#  "エラー":["text が文字列でないときは TypeError","text が空文字列のときは ValueError"],
#  "補足":["リンクの記法が一つも無ければ ok を真とする"]}
def markdown_link_check(text):
    if not isinstance(text, str):
        raise TypeError("text は文字列で指定してください")
    if text == "":
        raise ValueError("text は空にできません")

    empty_targets = []
    for match in _LINK_PATTERN.finditer(text):
        inner = match.group(2).strip()
        # 題名（"title"）の前にある最初の語を target とする。無ければ空
        target = inner.split()[0] if inner else ""
        if target == "":
            empty_targets.append(match.group(0))

    return {"ok": not empty_targets, "empty_targets": empty_targets}
