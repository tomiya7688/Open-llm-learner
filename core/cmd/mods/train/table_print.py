# 記録の表の印刷用の処理（第十四陣・U4133、U4135、U4137）。表だけの HTML 文字列、日付の列の統一（YYYY-MM-DD）、行数の上限で表を分けた Markdown を作る純粋な関数の集まり。外部へ通信せず、ファイルも書かない。
# {"責務":{"table_print":"記録の表を印刷向けの HTML にし、日付の列を統一し、大きな表を行数の上限で分ける"},
#  "処理":["HTML の記号（&、<、>、\"）を逃がして表だけの HTML を作る","日付の列の値を YYYY-MM-DD に直す（和暦は西暦へ、直せない値は空欄）","行数の上限で記録を分け、各表に同じ見出しを付ける"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし","通信":"なし"}}
import datetime
import re
import unicodedata

import records_table
import wareki

# 和暦の表記（例: 令和8年12月14日、平成元年1月8日）を、元号・年・月・日に分ける形
_WAREKI_RE = re.compile(r"^(明治|大正|昭和|平成|令和)(元|[0-9]+)年([0-9]{1,2})月([0-9]{1,2})日$")
# 西暦の表記（例: 2026-12-14、2026/1/5、2026年12月14日）を、年・月・日に分ける形
_SEIREKI_RE = re.compile(r"^([0-9]{4})[-/.年]([0-9]{1,2})[-/.月]([0-9]{1,2})日?$")


# {"責務":{"_escape_html":"HTML の記号（&、<、>、\"）を実体参照に逃がす"},
#  "処理":["& を最初に逃がし、続けて < > \" を逃がす（二重に逃がさないため & を先に扱う）"],
#  "引数":{"text":"逃がす前の文字列"},
#  "戻り値":{"型":"str","内容":"記号を &amp; &lt; &gt; &quot; に置き換えた文字列"},
#  "副作用":{"ファイル":"なし"},
#  "エラー":{}}
def _escape_html(text):
    # & を先に置き換えないと、後から足した実体参照の & まで二重に逃がしてしまう
    text = text.replace("&", "&amp;")
    text = text.replace("<", "&lt;").replace(">", "&gt;")
    text = text.replace('"', "&quot;")
    return text


# {"責務":{"_cell_html":"一つの値を表の欄に入れる文字列にする。欠損（キーが無い・None）は空欄"},
#  "処理":["キーが無い・None の時は空文字を返す","それ以外は文字列にしてから HTML の記号を逃がす"],
#  "引数":{"record":"辞書の一件","column":"列の名前"},
#  "戻り値":{"型":"str","内容":"欄の中に入れる文字列（欠損なら空文字）"},
#  "副作用":{"ファイル":"なし"},
#  "エラー":{}}
def _cell_html(record, column):
    value = record.get(column)
    # 欠損は表の欄を空欄にする
    if value is None:
        return ""
    return _escape_html(str(value))


# {"責務":{"to_print_html":"記録の表を、表だけの HTML の文字列にする（html・body などの外側は付けない）"},
#  "処理":["列の名前の重複を検査する（records_table と同じ規則）","見出しの行を作り、記号を逃がす","各件を行にし、欠損は空欄にする","table 要素だけを囲んで返す"],
#  "引数":{"records":"辞書のリスト","columns":"列の名前の並び"},
#  "戻り値":{"型":"str","内容":"<table> で始まり </table> で終わる HTML の文字列（改行区切り）。列が空なら空文字"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"ValueError":"列の名前が重複している時"}}
def to_print_html(records, columns):
    # 重複する列の名前は既存の表と同じ規則で拒否する
    records_table._check_columns(columns)
    if not columns:
        return ""
    lines = ["<table>", "<thead>", "<tr>"]
    for column in columns:
        lines.append("<th>" + _escape_html(str(column)) + "</th>")
    lines.append("</tr>")
    lines.append("</thead>")
    lines.append("<tbody>")
    for record in records:
        lines.append("<tr>")
        for column in columns:
            lines.append("<td>" + _cell_html(record, column) + "</td>")
        lines.append("</tr>")
    lines.append("</tbody>")
    lines.append("</table>")
    return "\n".join(lines) + "\n"


# {"責務":{"_date_text_to_iso":"日付の文字列を YYYY-MM-DD にする。西暦・和暦の表記を受け、直せない値は None"},
#  "処理":["全角を半角にする（NFKC）と前後の空白を消す","和暦の表記なら元号・年（元は 1）・月・日に分けて wareki で西暦に直す","西暦の表記なら年・月・日に分けて暦の上で正しいか確かめる","どちらでもなければ None を返す"],
#  "引数":{"text":"日付の文字列"},
#  "戻り値":{"型":"str または None","内容":"YYYY-MM-DD の文字列。直せない値は None"},
#  "副作用":{"ファイル":"なし"},
#  "エラー":{}}
def _date_text_to_iso(text):
    # 全角の数字や記号を半角にしてから形を調べる
    text = unicodedata.normalize("NFKC", text).strip()

    match = _WAREKI_RE.match(text)
    if match:
        era, year_text, month, day = match.groups()
        # 「元」は元年（1 年）として扱う
        year = 1 if year_text == "元" else int(year_text)
        try:
            # 元号の期間や未来の日付の判定は wareki に任せる
            year_value, month_value, day_value = wareki.from_wareki(era, year, int(month), int(day))
        except ValueError:
            return None
        return "%04d-%02d-%02d" % (year_value, month_value, day_value)

    match = _SEIREKI_RE.match(text)
    if match:
        year, month, day = (int(part) for part in match.groups())
        try:
            # 存在しない日付（2月30日など）は ValueError になるので空欄にする
            value = datetime.date(year, month, day)
        except ValueError:
            return None
        return value.isoformat()

    return None


# {"責務":{"normalize_date":"一つの日付の値を YYYY-MM-DD の文字列にする。直せない値は空欄"},
#  "処理":["欠損（None）と空の文字列は空欄にする","日付の型（date・datetime）はそのまま日付の部分を使う","文字列は _date_text_to_iso で直し、直せなければ空欄にする","それ以外の型（数値など）は空欄にする"],
#  "引数":{"value":"日付の値（文字列・date・datetime・None のいずれか）"},
#  "戻り値":{"型":"str","内容":"YYYY-MM-DD の文字列。直せない値・欠損は空文字"},
#  "副作用":{"ファイル":"なし"},
#  "エラー":{}}
def normalize_date(value):
    # 欠損と空の文字列は、日付の列の空欄にする
    if value is None:
        return ""
    # datetime は date の子クラスなので、先に datetime を判定して日付の部分だけを使う
    if isinstance(value, datetime.datetime):
        return value.date().isoformat()
    if isinstance(value, datetime.date):
        return value.isoformat()
    if isinstance(value, str):
        if value.strip() == "":
            return ""
        iso = _date_text_to_iso(value)
        return "" if iso is None else iso
    # 数値などの型は日付として読めないので空欄にする
    return ""


# {"責務":{"normalize_date_column":"記録の一覧の中の日付の列を YYYY-MM-DD に統一した新しい一覧を作る"},
#  "処理":["各件を浅いコピーにし、日付の列だけ normalize_date で直す","元の一覧と辞書は書き換えない","日付の列が無い件は、その列を空欄として加える"],
#  "引数":{"records":"辞書のリスト","column":"日付の列の名前"},
#  "戻り値":{"型":"list","内容":"日付の列を直した辞書のリスト（元の件数と順序は同じ）"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{}}
def normalize_date_column(records, column):
    result = []
    for record in records:
        # 元の辞書を変えないように、件ごとにコピーしてから直す
        copied = dict(record)
        copied[column] = normalize_date(record.get(column))
        result.append(copied)
    return result


# {"責務":{"_check_max_rows":"行数の上限が正の整数であることを確かめる"},
#  "処理":["真偽値は整数として扱わずに拒否する","整数でない値を拒否する","0 以下の値を拒否する"],
#  "引数":{"max_rows":"行数の上限"},
#  "戻り値":{"型":"なし","内容":"何も返さない"},
#  "副作用":{"ファイル":"なし"},
#  "エラー":{"ValueError":"整数でない、または 0 以下の時"}}
def _check_max_rows(max_rows):
    # 真偽値は整数の一種だが、行数の上限としては意味がないので拒否する
    if isinstance(max_rows, bool) or not isinstance(max_rows, int):
        raise ValueError("行数の上限は整数で指定してください")
    if max_rows <= 0:
        raise ValueError("行数の上限は 1 以上にしてください")


# {"責務":{"split_markdown_tables":"記録を行数の上限で分け、各表に同じ見出しを付けた Markdown の文字列のリストを作る"},
#  "処理":["行数の上限が正の整数か確かめる","列の名前の重複を検査する（records_table と同じ規則）","記録を上限ごとの塊に分け、各塊を Markdown の表にする","各表の前に同じ見出しの行を付ける"],
#  "引数":{"records":"辞書のリスト","columns":"列の名前の並び","heading":"各表に付ける見出しの文字列","max_rows":"一つの表に入れる最大の行数"},
#  "戻り値":{"型":"list","内容":"Markdown の文字列のリスト。記録が空なら空のリスト。各文字列は見出しと表で、末尾が改行"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"ValueError":"行数の上限が整数でない・0 以下の時、列の名前が重複している時"}}
def split_markdown_tables(records, columns, heading, max_rows):
    _check_max_rows(max_rows)
    records_table._check_columns(columns)
    tables = []
    # 上限ちょうどの塊で区切り、最後の塊だけ小さくなりうる
    for start in range(0, len(records), max_rows):
        chunk = records[start:start + max_rows]
        body = records_table.to_markdown(chunk, columns)
        tables.append("## " + heading + "\n\n" + body)
    return tables
