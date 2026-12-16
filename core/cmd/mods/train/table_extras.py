# 記録の表の合計行（U4125）、列の揃え（U4126）、CSV の読み戻し（U4129）、見出しの並べ替え（U4131）を行う純粋な関数の集まり。
# 表の文字列は records_table.to_markdown と to_csv で作り、ファイルは書かず、外部へ通信しない。
# {"責務":{"table_extras":"記録の表に合計行を足し、列の揃えを決め、CSV を読み戻して確かめ、見出しを並べ替える"},
#  "処理":["合計は数の列だけを足し、欠損は数えない","区切り行は数の列を右寄せ、それ以外を左寄せにする","CSV の読み戻しは csv モジュールで行い、元の記録と文字列として比べる","見出しの並べ替えは文字コード順で、同じ見出しは元の順を保つ"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし","通信":"なし","元データ":"渡された記録や一覧を書き換えない"}}
import csv
import io

import records_table


# {"責務":{"_check_unique":"列の名前に重複が無いかを確かめる"},
#  "引数":{"columns":"列の名前の並び"},"戻り値":"なし","エラー":"同じ名前の列が二つ以上あれば ValueError"}
def _check_unique(columns):
    seen = set()
    for name in columns:
        # 既に見た名前が来たら、見出しが重複しているので止める
        if name in seen:
            raise ValueError("列の名前が重複しています: %s" % (name,))
        seen.add(name)


# {"責務":{"_is_number":"値が数（整数または小数）かを判定する。真偽値は数に含めない"},
#  "引数":{"value":"判定する値"},"戻り値":"数なら True","エラー":"なし"}
def _is_number(value):
    # bool は int の仲間だが、表の数としては扱わない
    return isinstance(value, (int, float)) and not isinstance(value, bool)


# {"責務":{"add_total_row":"数の列だけを合計した行を、記録の末尾に足して返す"},
#  "処理":["列の名前の重複と、数の列が列に含まれるかを確かめる","数の列ごとに、値が欠損（キーが無い・None）でない件だけを足す","数でない値が混じっていれば、行番号つきの ValueError","合計行は数の列に合計、それ以外の列は None（空欄）にして末尾に足す"],
#  "引数":{"records":"辞書のリスト","columns":"表の列の名前の並び","number_columns":"合計する数の列の名前の並び（columns の部分集合）"},
#  "戻り値":{"型":"list","内容":"元の件に合計行を一つ足した新しいリスト。件が無ければ合計は 0 の行だけ"},
#  "副作用":{"ファイル":"なし","元データ":"records を書き換えない"},
#  "エラー":{"ValueError":"列が重複する時、数の列が列に無い時、数の列の値が数でない時（行番号つき）"}}
def add_total_row(records, columns, number_columns):
    _check_unique(columns)
    for name in number_columns:
        if name not in columns:
            raise ValueError("数の列が表の列にありません: %s" % (name,))

    totals = {}
    for name in number_columns:
        total = 0
        for number, record in enumerate(records, start=1):
            value = record.get(name)
            # 欠損は数えない
            if value is None:
                continue
            if not _is_number(value):
                raise ValueError("行 %d: 数の列 %s の値が数ではありません: %r" % (number, name, value))
            total += value
        totals[name] = total

    # 合計の対象でない列は空欄（None）にする
    total_row = {name: totals.get(name) for name in columns}
    return list(records) + [total_row]


# {"責務":{"divider_line":"Markdown の表の区切り行を、数の列は右寄せ、それ以外は左寄せで作る"},
#  "処理":["列の名前の重複と、数の列が列に含まれるかを確かめる","列の順に、数の列は ---: 、それ以外は :--- にする","パイプで区切り、前後に空白を付ける"],
#  "引数":{"columns":"表の列の名前の並び","number_columns":"右寄せにする数の列の名前の並び（columns の部分集合）"},
#  "戻り値":{"型":"str","内容":"改行を含まない区切り行。列が空なら空文字"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"ValueError":"列が重複する時、数の列が列に無い時"}}
def divider_line(columns, number_columns):
    _check_unique(columns)
    for name in number_columns:
        if name not in columns:
            raise ValueError("数の列が表の列にありません: %s" % (name,))
    if not columns:
        return ""
    cells = [("---:" if name in number_columns else ":---") for name in columns]
    return "| " + " | ".join(cells) + " |"


# {"責務":{"to_markdown_aligned":"records_table.to_markdown の表の区切り行を、数の列の揃えに合わせて置き換える"},
#  "処理":["records_table.to_markdown で表を作る","区切り行（二行目）を divider_line の結果に置き換える","列が空なら空文字を返す"],
#  "引数":{"records":"辞書のリスト","columns":"表の列の名前の並び","number_columns":"右寄せにする数の列の名前の並び"},
#  "戻り値":{"型":"str","内容":"改行で終わる Markdown の表の文字列。区切り行だけが揃えの指定を持つ"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"ValueError":"列が重複する時、数の列が列に無い時"}}
def to_markdown_aligned(records, columns, number_columns):
    text = records_table.to_markdown(records, columns)
    if not text:
        return ""
    # 表の一行目が見出し、二行目が区切り行なので、二行目だけを置き換える
    lines = text.split("\n")
    lines[1] = divider_line(columns, number_columns)
    return "\n".join(lines)


# {"責務":{"read_csv_rows":"CSV の文字列を読み戻し、見出しを鍵にした辞書のリストにする"},
#  "処理":["空文字なら空のリストを返す","csv モジュールで行に分ける（引用符の中の改行を保つ）","見出しの重複は ValueError","データ行の欄の数が見出しと違えば、行番号つきの ValueError","見出しが一列だけの時、空の行（空欄の件）は空文字の一欄として読む"],
#  "引数":{"text":"CSV の文字列（見出し行を先頭に持つ）"},
#  "戻り値":{"型":"list","内容":"見出しを鍵、値を文字列とする辞書のリスト"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"ValueError":"text が文字列でない時、見出しが重複する時、欄の数が合わない時（行番号つき）"}}
def read_csv_rows(text):
    if not isinstance(text, str):
        raise ValueError("CSV は文字列にしてください")
    if text == "":
        return []

    # newline="" にすると、引用符の中の改行を csv が正しく扱う
    rows = list(csv.reader(io.StringIO(text, newline="")))
    header = rows[0]
    _check_unique(header)

    records = []
    for number, row in enumerate(rows[1:], start=1):
        # 見出しが一列の表では、空欄の件は空の行として書かれるので空文字に直す
        if len(header) == 1 and row == []:
            row = [""]
        if len(row) != len(header):
            raise ValueError("行 %d: 欄の数が見出しと合いません" % number)
        records.append(dict(zip(header, row)))
    return records


# {"責務":{"check_csv_round_trip":"to_csv の結果を読み戻し、元の記録と文字列として一致するかを確かめる"},
#  "処理":["records_table.to_csv で CSV にする","read_csv_rows で読み戻す","元の記録を、欠損は空文字、それ以外は str にして比べる","件数または値が違えば、最初に違う行の番号つきの ValueError"],
#  "引数":{"records":"辞書のリスト","columns":"表の列の名前の並び"},
#  "戻り値":{"型":"list","内容":"読み戻した辞書のリスト（一致した時のみ）"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"ValueError":"一致しない時（行番号つき）、列が重複する時、列が空なのに件がある時"}}
def check_csv_round_trip(records, columns):
    text = records_table.to_csv(records, columns)
    read_back = read_csv_rows(text)

    # 元の記録を、読み戻した形（すべて文字列、欠損は空文字）に揃えてから比べる
    expected = []
    for record in records:
        expected.append({c: ("" if record.get(c) is None else str(record.get(c))) for c in columns})

    if len(read_back) != len(expected):
        raise ValueError("件数が一致しません: 元 %d 件、読み戻し %d 件" % (len(expected), len(read_back)))
    for number, (want, got) in enumerate(zip(expected, read_back), start=1):
        if want != got:
            raise ValueError("行 %d: 読み戻した値が元の記録と一致しません" % number)
    return read_back


# {"責務":{"sort_by_heading":"見出しと中身の組の並びを、見出しの文字コード順に並べ替える（同じ見出しは元の順を保つ）"},
#  "処理":["各組の見出しが文字列か確かめ、違えば ValueError","見出しを鍵に、安定ソートで並べ替える（Python の str の比較は文字コード順）","元の並びは変えず、新しいリストを返す"],
#  "引数":{"entries":"（見出し, 中身）の二つ組のリスト。見出しは文字列"},
#  "戻り値":{"型":"list","内容":"見出しの文字コード順に並んだ、新しい二つ組のリスト"},
#  "副作用":{"ファイル":"なし","元データ":"entries を書き換えない"},
#  "エラー":{"ValueError":"二つ組でない時、見出しが文字列でない時"}}
def sort_by_heading(entries):
    for entry in entries:
        if not isinstance(entry, tuple) or len(entry) != 2:
            raise ValueError("各項目は（見出し, 中身）の二つ組にしてください")
        if not isinstance(entry[0], str):
            raise ValueError("見出しは文字列にしてください")
    # sorted は安定ソートなので、同じ見出しは元の順を保つ
    return sorted(entries, key=lambda entry: entry[0])
