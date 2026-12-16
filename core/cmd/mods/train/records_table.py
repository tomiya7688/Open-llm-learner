# 記録の表（辞書のリスト）を Markdown と CSV の文字列にし、列の選択と並べ替えを行う純粋な関数の集まり。外部へ通信せず、ファイルも書かない（U4107〜U4110、U4119）。
# {"責務":{"records_table":"辞書のリストを表の文字列にする。欠損は空欄にし、表を壊す文字は書き換えるか引用符で囲む"},
#  "処理":["列の名前に重複が無いかを検査する","値を文字列にし、欠損（キーが無い・None）は空欄にする","Markdown ではパイプを \\| に、改行を空白に書き換える","CSV では カンマ・引用符・改行を含む値だけを引用符で囲み、引用符を二重にする","列の選択と並べ替えでは、欠損を最後に置く"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし","通信":"なし"}}


# {"責務":{"_check_columns":"列の名前に重複が無いかを検査する"},
#  "引数":{"columns":"列の名前の並び"},"戻り値":"なし","エラー":"同じ名前の列が二つ以上あれば ValueError"}
def _check_columns(columns):
    seen = set()
    for name in columns:
        # 既に見た名前が来たら、見出しが重複しているので止める
        if name in seen:
            raise ValueError("列の名前が重複しています: " + str(name))
        seen.add(name)


# {"責務":{"_cell_text":"一つの値を表に入れる文字列にする。欠損は空欄"},
#  "引数":{"record":"辞書の一件","column":"列の名前"},"戻り値":"値の文字列（欠損なら空文字）","エラー":"なし"}
def _cell_text(record, column):
    value = record.get(column)
    # キーが無い場合も None の場合も、空欄として扱う
    if value is None:
        return ""
    return str(value)


# {"責務":{"_md_cell":"Markdown の表の一つの欄に入れられるように、パイプと改行を書き換える"},
#  "引数":{"text":"値の文字列"},"戻り値":"パイプを \\| にし、改行を空白にした文字列","エラー":"なし"}
def _md_cell(text):
    # パイプは表の区切りと見分けがつかないので、エスケープする
    text = text.replace("|", "\\|")
    # 改行は表の行を壊すので、CRLF を一つの空白にしてから残りを空白にする
    text = text.replace("\r\n", " ").replace("\n", " ").replace("\r", " ")
    return text


# {"責務":{"_csv_cell":"CSV の一つの欄に入れる文字列にする。カンマ・引用符・改行を含む時だけ引用符で囲む"},
#  "引数":{"text":"値の文字列"},"戻り値":"必要なら引用符で囲み、中の引用符を二重にした文字列","エラー":"なし"}
def _csv_cell(text):
    if any(ch in text for ch in ',"\r\n'):
        # 引用符の中では、引用符そのものを二つ重ねて書く
        return '"' + text.replace('"', '""') + '"'
    return text


# {"責務":{"to_markdown":"辞書のリストを Markdown の表の文字列にする（見出し行・区切り行・データ行）"},
#  "処理":["列の名前の重複を検査する","列が空なら空文字を返す","見出し行と区切り行を作る","各件を欄に並べて行にする"],
#  "引数":{"records":"辞書のリスト","columns":"列の名前の並び"},
#  "戻り値":"改行で終わる Markdown の表の文字列。records が空なら見出しと区切りだけ",
#  "エラー":"列の名前が重複していれば ValueError",
#  "副作用":{"ファイル":"なし"}}
def to_markdown(records, columns):
    _check_columns(columns)
    if not columns:
        return ""
    header = "| " + " | ".join(_md_cell(str(c)) for c in columns) + " |"
    divider = "| " + " | ".join("---" for _ in columns) + " |"
    lines = [header, divider]
    for record in records:
        cells = [_md_cell(_cell_text(record, c)) for c in columns]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


# {"責務":{"to_csv":"辞書のリストを CSV の文字列にする（見出し行とデータ行）"},
#  "処理":["列の名前の重複を検査する","列が空なら空文字を返す","見出し行を作る","各件を欄に並べ、必要な値だけ引用符で囲む"],
#  "引数":{"records":"辞書のリスト","columns":"列の名前の並び"},
#  "戻り値":"改行で終わる CSV の文字列。区切りはカンマ。records が空なら見出し行だけ",
#  "エラー":"列の名前が重複していれば ValueError",
#  "副作用":{"ファイル":"なし"}}
def to_csv(records, columns):
    _check_columns(columns)
    if not columns:
        return ""
    lines = [",".join(_csv_cell(str(c)) for c in columns)]
    for record in records:
        cells = [_csv_cell(_cell_text(record, c)) for c in columns]
        lines.append(",".join(cells))
    return "\n".join(lines) + "\n"


# {"責務":{"select":"列を選んで指定の順に並べ、必要なら一つの列の値で並べ替える"},
#  "処理":["各件から指定の列だけを、指定の順で取り出す","存在しない列は None（表では空欄）にする","sort_key があれば、その列の値で昇順に並べる（安定ソート）","sort_key の値が欠損（キーが無い・None）の件は最後に置く"],
#  "引数":{"records":"辞書のリスト","columns":"取り出す列の名前の並び","sort_key":"並べ替えに使う列の名前。None なら元の順"},
#  "戻り値":"選んだ列だけの辞書のリスト",
#  "エラー":"sort_key の値に比べられない型が混じると TypeError",
#  "副作用":{"ファイル":"なし","元データ":"書き換えない"}}
def select(records, columns, sort_key=None):
    # 元の件と取り出した件の組にしておき、並べ替えは元の値で行う
    picked = [(record, {c: record.get(c) for c in columns}) for record in records]
    if sort_key is not None:
        present = [p for p in picked if p[0].get(sort_key) is not None]
        missing = [p for p in picked if p[0].get(sort_key) is None]
        # 安定ソートなので、同じ値の件は元の順を保つ
        present.sort(key=lambda p: p[0][sort_key])
        picked = present + missing
    return [selected for _, selected in picked]
