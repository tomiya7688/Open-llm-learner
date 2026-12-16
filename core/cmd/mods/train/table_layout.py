# 表の文字の幅の数えと、列の幅の揃え（U4138）と、記録の欠損の集計（U4139）。
# 描画と外部通信は行わない。標準ライブラリだけを使う。
import unicodedata

# 全角として数える East Asian Width の区分（W: Wide, F: Fullwidth）
WIDE_CLASSES = ("W", "F")

# 区切り行の "---" の最小の幅（Markdown の区切りとして最低限の長さ）
MIN_SEPARATOR_WIDTH = 3


# {"責務":{"display_width":"文字列の表示上の幅を返す（全角は 2、半角は 1）"},
#  "処理":["各文字の East Asian Width が W・F なら 2、それ以外は 1 として足す"],
#  "引数":{"text":"幅を数える文字列"},
#  "戻り値":{"型":"int","内容":"表示上の幅（0 以上）"},
#  "副作用":{"ファイル":"なし"},
#  "エラー":{"TypeError":"text が str でない場合"}}
def display_width(text):
    # 文字列でなければ幅を数えられないので、先に型を確かめる
    if not isinstance(text, str):
        raise TypeError("幅を数える値は文字列で指定してください")
    width = 0
    for char in text:
        # 全角（W・F）は 2、それ以外（半角・結合文字など）は 1 として数える
        if unicodedata.east_asian_width(char) in WIDE_CLASSES:
            width += 2
        else:
            width += 1
    return width


# {"責務":{"_pad":"文字列の右側を空白で埋め、表示上の幅を指定の幅にそろえる"},
#  "処理":["現在の表示幅を数える","指定の幅との差の分だけ右に空白を足す"],
#  "引数":{"text":"埋める文字列","width":"そろえる表示幅"},
#  "戻り値":{"型":"str","内容":"空白で埋めた文字列"},
#  "副作用":{"ファイル":"なし"},
#  "エラー":{}}
def _pad(text, width):
    # 幅がすでに足りていれば空白は足さない（負の数で掛けないように max で 0 に抑える）
    return text + " " * max(0, width - display_width(text))


# {"責務":{"_check_cells":"表の見出しと行の形（文字列・列数）を確かめる"},
#  "処理":["見出しが文字列の一覧であることを確かめる","各行が見出しと同じ列数の一覧であることを確かめる","各セルが文字列であることを確かめる"],
#  "引数":{"header":"見出しの一覧","rows":"行の一覧（各行はセルの一覧）"},
#  "戻り値":"なし（問題があれば例外）",
#  "副作用":{"ファイル":"なし"},
#  "エラー":{"ValueError":"見出しが空・列数が違う・セルが文字列でない場合"}}
def _check_cells(header, rows):
    # 見出しは一つ以上の文字列の一覧でなければならない
    if not isinstance(header, (list, tuple)) or len(header) == 0:
        raise ValueError("見出しは一つ以上の文字列の一覧で指定してください")
    for cell in header:
        if not isinstance(cell, str):
            raise ValueError("見出しの値は文字列で指定してください")
    # 各行の列数が見出しと一致し、セルが文字列であることを確かめる
    for line_no, row in enumerate(rows, start=1):
        if not isinstance(row, (list, tuple)) or len(row) != len(header):
            raise ValueError(f"{line_no} 行目の列数が見出しと違います")
        for cell in row:
            if not isinstance(cell, str):
                raise ValueError(f"{line_no} 行目のセルは文字列で指定してください")


# {"責務":{"align_table":"見出しと行から、列の幅をそろえた Markdown の表の文字列を作る"},
#  "処理":["見出しと行の形を検査する","列ごとに見出しと各セルの表示幅の最大を求める（区切り行の最小幅を下限にする）","各セルを列の幅まで空白で埋め、| で区切って行にする","見出し・区切り行・各行を改行で結ぶ"],
#  "引数":{"header":"見出しの文字列の一覧","rows":"行の一覧（各行は見出しと同じ列数の文字列の一覧。空の一覧も可）"},
#  "戻り値":{"型":"str","内容":"見出し・区切り行・各行からなる Markdown の表（末尾に改行なし）"},
#  "副作用":{"ファイル":"なし"},
#  "エラー":{"ValueError":"見出しが空・列数が違う・セルが文字列でない場合"}}
def align_table(header, rows):
    # 形が正しくなければ、表を作る前に止める
    _check_cells(header, rows)
    # 列ごとの幅は、見出し・各セル・区切り行の最小幅の最大
    widths = [max(MIN_SEPARATOR_WIDTH, display_width(name)) for name in header]
    for row in rows:
        for col, cell in enumerate(row):
            widths[col] = max(widths[col], display_width(cell))
    # 見出し行を作る
    lines = [_format_line(header, widths)]
    # 区切り行は各列の幅の "-" で作る
    lines.append("| " + " | ".join("-" * width for width in widths) + " |")
    # 各行を同じ幅で作る
    for row in rows:
        lines.append(_format_line(row, widths))
    return "\n".join(lines)


# {"責務":{"_format_line":"セルの一覧を、列の幅にそろえた Markdown の行の文字列にする"},
#  "処理":["各セルを対応する列の幅まで空白で埋める","| で区切り、両端に | と空白を付ける"],
#  "引数":{"cells":"セルの一覧（文字列）","widths":"列ごとの表示幅の一覧"},
#  "戻り値":{"型":"str","内容":"一行の Markdown の表の文字列"},
#  "副作用":{"ファイル":"なし"},
#  "エラー":{}}
def _format_line(cells, widths):
    # 各セルを列の幅まで埋めてから、区切りの | で結ぶ
    padded = [_pad(cell, width) for cell, width in zip(cells, widths)]
    return "| " + " | ".join(padded) + " |"


# {"責務":{"_is_missing":"一つの値が欠損（キーが無い・None・空文字）かを判定する"},
#  "処理":["値が欠損の印（None）か空文字なら欠損とみなす","それ以外は欠損でない"],
#  "引数":{"value":"判定する値（キーが無い時は呼び出し側で None を渡す）"},
#  "戻り値":{"型":"bool","内容":"欠損なら True"},
#  "副作用":{"ファイル":"なし"},
#  "エラー":{}}
def _is_missing(value):
    # None と空文字（str の "" のみ）を欠損として扱う
    return value is None or value == ""


# {"責務":{"count_missing":"列ごとに欠損の件数を数え、列名と件数の表として返す"},
#  "処理":["記録が dict の一覧であることを確かめる","列の順に、キーが無い・None・空文字の件数を数える","結果を（列名, 件数）の一覧として返す"],
#  "引数":{"records":"記録の一覧（各記録は列名をキーとする dict。空の一覧も可）","columns":"数える列名の一覧"},
#  "戻り値":{"型":"list","内容":"（列名, 欠損の件数）の tuple の一覧。列の順に並ぶ"},
#  "副作用":{"ファイル":"なし"},
#  "エラー":{"ValueError":"記録が dict でない・列名が文字列でない場合"}}
def count_missing(records, columns):
    # 記録の形を先に確かめる
    for line_no, record in enumerate(records, start=1):
        if not isinstance(record, dict):
            raise ValueError(f"{line_no} 件目の記録は dict で指定してください")
    result = []
    for column in columns:
        if not isinstance(column, str):
            raise ValueError("列名は文字列で指定してください")
        # キーが無い記録は、値を None として欠損に数える
        missing = sum(1 for record in records if _is_missing(record.get(column)))
        result.append((column, missing))
    return result
