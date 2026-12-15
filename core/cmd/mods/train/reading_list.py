# 読書の一覧（U3610）。書名・著者・読了日（省略可）の CSV 文字列から、重複した書名の一覧、重複を除いて著者順に並べた書名の一覧、著者別の件数、読了件数を出す純粋な関数。
# 決めた点: 1行目は見出しで、「書名」「著者」が必要。「読了日」列は省略可（無ければ全て未読）。セルの前後の空白は除き、空のセルの行は読了日の無い行として扱う。空行は読み飛ばす。読了件数は重複を除く前の、読了日のある行の数。並べ替えは文字列の順（コードポイント順）。
# 読んだ CSV は標準ライブラリの csv で読む。ファイルや外部には触れない。不正な入力は ValueError で止める。
import csv
import datetime
import io


# {"責務":"CSV の見出し行を検査し、書名・著者・読了日の列の位置を返す",
#  "処理":["見出し行に「書名」「著者」があることを確かめる","「読了日」列の有無を調べる（無ければ None）","見出しの前後の空白を除いて位置を決める"],
#  "引数":{"header":"見出し行（csv.reader が返した str の list）"},
#  "戻り値":{"tuple":"(書名の列番号, 著者の列番号, 読了日の列番号または None, 見出しの長さ)"},
#  "副作用":"なし",
#  "エラー":{"ValueError":"見出しに「書名」「著者」が無い、または同じ名前の列が重なる場合"}}
def _header_index(header):
    names = [h.strip() for h in header]
    if len(set(names)) != len(names):
        raise ValueError("CSV の見出しに同じ名前の列があります")
    if "書名" not in names or "著者" not in names:
        raise ValueError("CSV の見出しには「書名」と「著者」が必要です")
    title_i = names.index("書名")
    author_i = names.index("著者")
    read_i = names.index("読了日") if "読了日" in names else None
    return title_i, author_i, read_i, len(names)


# {"責務":"CSV の本文の一行を検査し、書名・著者・読了日（無ければ None）を取り出す",
#  "処理":["行の列数が見出しと同じことを確かめる","書名と著者の空白を除き、空でないことを確かめる","読了日の列があり値が空でなければ ISO の日付として読む"],
#  "引数":{"cells":"CSV の一行（str の list）","idx":"_header_index が返した列番号の組","line":"行の番号（エラー文に使う）"},
#  "戻り値":{"tuple":"(書名, 著者, 読了日の date または None)"},
#  "副作用":"なし",
#  "エラー":{"ValueError":"列数が見出しと違う、書名・著者が空、読了日が ISO の日付でない場合"}}
def _book_row(cells, idx, line):
    title_i, author_i, read_i, width = idx
    if len(cells) != width:
        raise ValueError(f"{line} 行目の列数が見出しと揃っていません")
    cells = [c.strip() for c in cells]
    title = cells[title_i]
    author = cells[author_i]
    if title == "":
        raise ValueError(f"{line} 行目の書名が空です")
    if author == "":
        raise ValueError(f"{line} 行目の著者が空です")
    read_on = None
    if read_i is not None and cells[read_i] != "":
        try:
            read_on = datetime.date.fromisoformat(cells[read_i])
        except ValueError:
            raise ValueError(f"{line} 行目の読了日 {cells[read_i]!r} は ISO の日付（YYYY-MM-DD）で指定してください")
    return title, author, read_on


# {"責務":"読書の CSV 文字列から、重複した書名・重複を除いた著者順の一覧・著者別の件数・読了件数を出す",
#  "処理":["csv 文字列であることを確かめる","csv.reader で読み、見出し行を検査する","本文の各行を検査する（空行は読み飛ばす）","書名と著者の組で重複を除き、著者順（同じ著者なら書名順）に並べる","書名が二行以上にある書名を重複一覧にし、著者別の件数を数える","読了日のある行の数を読了件数にする"],
#  "引数":{"text":"CSV の文字列。1行目は見出しで「書名」「著者」が必要、「読了日」は省略可"},
#  "戻り値":{"dict":"duplicate_titles（重複した書名の list、名前順）、books（重複を除いた {\"書名\", \"著者\"} の list、著者順）、by_author（著者名をキーに件数を持つ dict、著者順）、read_count（読了日のある行の数）"},
#  "副作用":"なし",
#  "エラー":{"ValueError":"text が str でない、見出しが無い・不正、行の列数が揃わない、書名・著者が空、読了日が不正な場合"},
#  "補足":"重複の判定は前後の空白を除いた文字列の完全一致。読了件数は重複を除く前の行で数える"}
def summarize_reading(text):
    if not isinstance(text, str):
        raise ValueError("text は CSV の文字列で指定してください")
    try:
        rows = [r for r in csv.reader(io.StringIO(text)) if r]
    except csv.Error as e:
        raise ValueError(f"CSV を読めません: {e}")
    if not rows:
        raise ValueError("CSV に見出し行がありません")

    idx = _header_index(rows[0])
    records = []
    for n, cells in enumerate(rows[1:], start=2):
        records.append(_book_row(cells, idx, n))

    # 書名の出現数（重複の判定用）と、書名と著者の組（重複除去用）
    title_count = {}
    pairs = set()
    read_count = 0
    for title, author, read_on in records:
        title_count[title] = title_count.get(title, 0) + 1
        pairs.add((title, author))
        if read_on is not None:
            read_count += 1

    duplicate_titles = sorted(t for t, c in title_count.items() if c >= 2)
    books = sorted(pairs, key=lambda p: (p[1], p[0]))
    by_author = {}
    for _title, author in books:
        by_author[author] = by_author.get(author, 0) + 1

    return {
        "duplicate_titles": duplicate_titles,
        "books": [{"書名": t, "著者": a} for t, a in books],
        "by_author": by_author,
        "read_count": read_count,
    }
