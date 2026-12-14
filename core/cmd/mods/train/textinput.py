# 学習データのフォルダに入れる、Markdown とコードのファイルの扱い（U265）。
# 拡張子ごとに種類を決め、文字コードと改行を揃えるが、見出し・コードブロック・字下げ（インデント）は変えない。
# {"責務":{"module":"拡張子から種類（text・markdown・code・subtitle）を決め、読んだバイト列を学習用に揃える"},
#  "処理":["拡張子が学習に使える種類か調べる","text は中身を変えない（既存の成果物の大きさと一致させる）","markdown と code は BOM と CRLF を取り、コードブロックの中は行末の空白も残す"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import io
import re
import zipfile
import zlib
import xml.etree.ElementTree as ET

# 拡張子 → 種類。ここに無い拡張子は学習データに含めない
KINDS = {
    ".txt": "text",
    ".csv": "text",  # 表計算の CSV は中身を変えずに text として読む（U1602）
    ".xlsx": "table",  # Excel は最初のシートを表の文字にして読む（U1603）
    ".pdf": "pdf",  # PDF は表示されたテキストだけを読む（U1604）
    ".docx": "docx",  # Word は段落の文字を改行で結んで読む（U1701）
    ".sgf": "text", ".musicxml": "text",  # 囲碁の棋譜と楽譜は中身が文字なので、そのまま text として読む（U1702）
    ".srt": "subtitle", ".vtt": "subtitle",  # 字幕は本文だけを残す（U1601）
    ".md": "markdown", ".markdown": "markdown",
    ".py": "code", ".go": "code", ".js": "code", ".ts": "code", ".c": "code", ".h": "code",
    ".java": "code", ".rs": "code", ".sh": "code", ".rb": "code", ".sql": "code",
}
FENCE = re.compile(r"^\s*(```|~~~)")
CUE_NUMBER = re.compile(r"^\d+$")  # 字幕の番号だけの行
TAG = re.compile(r"<[^>]*>")  # 字幕の HTML 風のタグ（<i>、</i>、<c.color> など）
MAX_XLSX_BYTES = 64 * 1024 * 1024  # .xlsx を展開した後の合計の上限（64 MB）
SS_NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"  # SpreadsheetML の名前空間
REL_NS = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"  # 参照 id の名前空間
PKG_REL_NS = "{http://schemas.openxmlformats.org/package/2006/relationships}"  # 関係ファイルの名前空間
MAX_PDF_STREAM_BYTES = 64 * 1024 * 1024  # PDF の一つの中身を展開した後の上限（64 MB）
PDF_STREAM = re.compile(rb"stream\r?\n(.*?)\r?\nendstream", re.S)  # PDF の stream から endstream までの中身
PDF_FLATE = re.compile(rb"/Filter\s*\[?\s*/FlateDecode\b")  # 辞書の圧縮の指定（FlateDecode）
PDF_DICT_WINDOW = 512  # stream の直前の辞書を探す範囲（バイト）
MAX_DOCX_BYTES = 64 * 1024 * 1024  # .docx を展開した後の合計の上限（64 MB）
W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"  # WordprocessingML の名前空間
# PDF の命令の字句。文字列（括弧）は別に読むので、ここでは空白・コメント・配列・16進の文字列・演算子・その他を分ける
PDF_TOKEN = re.compile(
    rb"\s+|%[^\r\n]*|(?P<arr>[\[\]])|(?P<hex><[0-9A-Fa-f\s]*>)|/[^\s/\[\]()<>{}%]*"
    rb"|[+-]?(?:\d+\.?\d*|\.\d+)|(?P<op>[A-Za-z'\"*]+)|.",
    re.S,
)
PDF_ESCAPES = {ord("n"): 0x0A, ord("r"): 0x0D, ord("t"): 0x09, ord("b"): 0x08, ord("f"): 0x0C,
               ord("("): 0x28, ord(")"): 0x29, ord("\\"): 0x5C}  # 文字列の 1 字のエスケープ


def accepted_kind(name):
    # {"責務":{"accepted_kind":"ファイル名から学習に使う種類を返す（使わない拡張子は None）"},
    #  "引数":{"name":"ファイル名（相対パスでもよい）"},"戻り値":{"kind":"text・markdown・code・table・subtitle のどれか、または None"}}
    dot = name.rfind(".")
    if dot < 0:
        return None
    return KINDS.get(name[dot:].lower())


def normalize(raw, kind):
    # {"責務":{"normalize":"読んだバイト列を、種類に合わせて学習用に揃える"},
    #  "処理":["text はそのまま返す","table は .xlsx として _read_xlsx で表の文字にする（バイト列はそのまま zip として読む）","BOM を取り、CRLF を LF にする","markdown は、コードブロックの外の行末の空白だけを取る。コードブロックの中は変えない","code は行末の空白を取り、字下げは変えない","subtitle は時刻・番号・WEBVTT・NOTE・タグを除き、本文の行だけを改行で結ぶ"],
    #  "引数":{"raw":"ファイルのバイト列","kind":"text・markdown・code・table・subtitle"},"戻り値":{"data":"揃えたバイト列"},
    #  "エラー":"UTF-8 でない場合は UnicodeDecodeError（呼び出し側で入力の誤りにする）。table の壊れた・上限超えの .xlsx は ValueError"}
    if kind == "text":
        return raw
    if kind == "pdf":
        return (_pdf_text(raw) + "\n").encode("utf-8")  # 取れた文字を改行で結び、最後に改行を一つ付ける
    if kind == "table":
        return _read_xlsx(raw)
    if kind == "docx":
        return _read_docx(raw)
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]  # UTF-8 の BOM を取る
    text = raw.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
    if kind == "subtitle":
        return _subtitle_body(text).encode("utf-8")
    if kind == "code":
        lines = [line.rstrip() for line in text.split("\n")]
    else:
        lines, in_fence = [], False
        for line in text.split("\n"):
            if FENCE.match(line):
                in_fence = not in_fence
                lines.append(line.rstrip())
            elif in_fence:
                lines.append(line)  # コードブロックの中は、行末の空白も含めてそのまま残す
            else:
                lines.append(line.rstrip())
    return "\n".join(lines).encode("utf-8")


def _subtitle_body(text):
    # {"責務":{"_subtitle_body":"字幕（SRT・WebVTT）の本文だけを、改行で結んだ文字列にする"},
    #  "処理":["先頭の WEBVTT の見出し行を除く","空行で段落に分け、NOTE で始まる段落は捨てる","番号だけの行と、時刻（--> を含む）の行を捨てる","残った行からタグを取り、空になった行は捨てる","行を改行で結び、最後に改行を一つ付ける（本文が無ければ空文字）"],
    #  "引数":{"text":"改行を LF に揃えた字幕の文字列"},"戻り値":{"body":"本文の行を改行で結んだ文字列"},
    #  "副作用":{"ファイル":"なし"}}
    lines = text.split("\n")
    if lines and lines[0].startswith("WEBVTT"):
        lines = lines[1:]  # WebVTT の見出し行は本文ではない
    # 空行で段落に分ける（連続する空行は一つの区切りとして扱う）
    paragraphs, current = [], []
    for line in lines:
        if line.strip() == "":
            if current:
                paragraphs.append(current)
                current = []
        else:
            current.append(line)
    if current:
        paragraphs.append(current)
    body = []
    for para in paragraphs:
        head = para[0]
        if head == "NOTE" or head.startswith(("NOTE ", "NOTE\t")):
            continue  # NOTE の段落は注釈なので学習に使わない
        for line in para:
            if "-->" in line or CUE_NUMBER.match(line.strip()):
                continue  # 時刻行と番号だけの行は捨てる
            kept = TAG.sub("", line).strip()
            if kept:
                body.append(kept)
    return "".join(line + "\n" for line in body)


def _read_xlsx(raw):
    # {"責務":{"_read_xlsx":"Excel（.xlsx）の最初のシートを、セルの値をタブで結んだ行の文字にする"},
    #  "処理":["zip として開き、展開後の合計が上限を超えたら拒否する","最初のシートの部品を workbook と関係ファイルから決める（無ければ sheet1.xml）","共有文字列を集める（無ければ空）","行ごとに、列の位置で空いた列を空文字で埋めて値を並べる","末尾の空の値を取り、全部空の行は捨てる","行をタブで結び、改行で終える"],
    #  "引数":{"raw":"ファイルのバイト列（.xlsx）"},
    #  "戻り値":{"data":"UTF-8 のバイト列（行は改行で結び、最後に改行を一つ付ける）"},
    #  "エラー":"zip として開けない・必要な部品が無い・XML が壊れている・DTD を含む・展開後が上限を超える時は ValueError",
    #  "副作用":{"ファイル":"なし"}}
    try:
        zf = zipfile.ZipFile(io.BytesIO(raw))
    except zipfile.BadZipFile as e:
        raise ValueError("壊れた .xlsx です（zip として開けません）") from e
    with zf:
        # ヘッダーに書かれた展開後の大きさを、先に合計して上限と比べる
        if sum(info.file_size for info in zf.infolist()) > MAX_XLSX_BYTES:
            raise ValueError(".xlsx の展開後の大きさが上限（64 MB）を超えています")
        names = set(zf.namelist())
        used = 0  # 実際に読んだ合計（ヘッダーの値が嘘でも上限を超えないようにする）

        def read(name):
            # 部品を上限つきで読む。上限を超えたら ValueError
            nonlocal used
            try:
                with zf.open(name) as f:
                    data = f.read(MAX_XLSX_BYTES - used + 1)
            except (KeyError, zipfile.BadZipFile, zlib.error, NotImplementedError) as e:
                raise ValueError(f".xlsx の部品を読めません: {name}") from e
            used += len(data)
            if used > MAX_XLSX_BYTES:
                raise ValueError(".xlsx の展開後の大きさが上限（64 MB）を超えています")
            return data

        sheet_path = _first_sheet_path(read, names)
        shared = []
        if "xl/sharedStrings.xml" in names:
            shared = _shared_strings(_parse_xml(read("xl/sharedStrings.xml")))
        sheet = _parse_xml(read(sheet_path))
    lines = []
    for row in sheet.iter(SS_NS + "row"):
        values = _row_values(row, shared)
        while values and values[-1] == "":
            values.pop()  # 行の末尾の空の値は取る
        if values:
            lines.append("\t".join(values))  # 全部空の行は、ここで捨てられる
    return "".join(line + "\n" for line in lines).encode("utf-8")


def _read_docx(raw):
    # {"責務":{"_read_docx":"Word（.docx）の段落の文字を、段落ごとに改行で結んだ文字にする"},
    #  "処理":["zip として開き、展開後の合計が上限を超えたら拒否する","word/document.xml が無ければ拒否する","上限つきで読み、DTD を含めば拒否する","w:p を文書の順に取り、中の w:t の文字を連結する","空の段落は一つの空行にし、連続する空行は一つにまとめる（末尾の空行は取る）","行を改行で結び、最後に改行を一つ付ける"],
    #  "引数":{"raw":"ファイルのバイト列（.docx）"},
    #  "戻り値":{"data":"UTF-8 のバイト列（最後は改行一つ。段落が無ければ空）"},
    #  "エラー":"zip として開けない・word/document.xml が無い・XML が壊れている・DTD を含む・展開後が上限を超える時は ValueError",
    #  "副作用":{"ファイル":"なし"}}
    try:
        zf = zipfile.ZipFile(io.BytesIO(raw))
    except zipfile.BadZipFile as e:
        raise ValueError("壊れた .docx です（zip として開けません）") from e
    with zf:
        # 展開後の合計を、ヘッダーの値で先に比べて上限を超えたら拒否する
        if sum(info.file_size for info in zf.infolist()) > MAX_DOCX_BYTES:
            raise ValueError(".docx の展開後の大きさが上限（64 MB）を超えています")
        if "word/document.xml" not in zf.namelist():
            raise ValueError(".docx に word/document.xml がありません")
        try:
            with zf.open("word/document.xml") as f:
                data = f.read(MAX_DOCX_BYTES + 1)  # 上限より一つ多く読み、超えたかを見る
        except (KeyError, zipfile.BadZipFile, zlib.error, NotImplementedError, RuntimeError) as e:
            raise ValueError("word/document.xml を読めません") from e
    if len(data) > MAX_DOCX_BYTES:
        raise ValueError(".docx の展開後の大きさが上限（64 MB）を超えています")
    if b"<!DOCTYPE" in data:
        raise ValueError(".docx の XML に DTD は使えません")  # 外部の実体を読ませないため
    root = _parse_xml(data)
    lines = []
    for para in root.iter(W_NS + "p"):
        line = "".join(t.text or "" for t in para.iter(W_NS + "t"))
        if line == "" and lines and lines[-1] == "":
            continue  # 連続する空の段落は一つの空行にまとめる
        lines.append(line)
    while lines and lines[-1] == "":
        lines.pop()  # 末尾の空行は取り、最後の改行は一つにする
    return "".join(line + "\n" for line in lines).encode("utf-8")


def _first_sheet_path(read, names):
    # {"責務":{"_first_sheet_path":"最初のシートの部品の場所を、workbook と関係ファイルから決める"},
    #  "処理":["xl/workbook.xml の最初の sheet の参照 id を取る","関係ファイルで同じ id の Target を探す","Target が / で始まれば絶対、それ以外は xl/ からの相対にする","見つからなければ xl/worksheets/sheet1.xml"],
    #  "引数":{"read":"部品を上限つきで読む関数","names":"zip の中の部品名の集合"},
    #  "戻り値":{"path":"シートの部品名"},
    #  "エラー":"workbook や関係ファイルの XML が壊れていれば ValueError"}
    default = "xl/worksheets/sheet1.xml"
    if "xl/workbook.xml" not in names or "xl/_rels/workbook.xml.rels" not in names:
        return default
    workbook = _parse_xml(read("xl/workbook.xml"))
    first = workbook.find(f"{SS_NS}sheets/{SS_NS}sheet")
    if first is None or first.get(REL_NS + "id") is None:
        return default
    rel_id = first.get(REL_NS + "id")
    rels = _parse_xml(read("xl/_rels/workbook.xml.rels"))
    for rel in rels.iter(PKG_REL_NS + "Relationship"):
        if rel.get("Id") == rel_id and rel.get("Target"):
            target = rel.get("Target")
            return target.lstrip("/") if target.startswith("/") else "xl/" + target
    return default


def _shared_strings(root):
    # {"責務":{"_shared_strings":"共有文字列（sharedStrings.xml）の <si> ごとに、中の <t> の文字を連結して並べる"},
    #  "処理":["<si> を順に見る","その中の <t> の文字を順に連結する（リッチテキストの複数の run も含む）"],
    #  "引数":{"root":"sharedStrings.xml の根の要素"},"戻り値":{"strings":"文字列の並び（添字で引く）"},
    #  "副作用":{"ファイル":"なし"}}
    return ["".join(t.text or "" for t in si.iter(SS_NS + "t")) for si in root.iter(SS_NS + "si")]


def _row_values(row, shared):
    # {"責務":{"_row_values":"一つの <row> の各セルの値を、列の位置の順に並べる"},
    #  "処理":["各 <c> の r 属性の英字を列番号（A=1）に直す（無ければ直前の列の次）","空いた列は空文字で埋める","t=s は共有文字列を引き、t=inlineStr は <is> の <t> を取り、それ以外は <v> の文字をそのまま使う"],
    #  "引数":{"row":"<row> 要素","shared":"共有文字列の並び"},
    #  "戻り値":{"values":"列の順に並んだ文字列の並び"},
    #  "エラー":"共有文字列の添字が範囲外なら ValueError",
    #  "副作用":{"ファイル":"なし"}}
    cells = {}
    last = 0
    for cell in row.findall(SS_NS + "c"):
        col = _column_index(cell.get("r"))
        if col is None:
            col = last + 1  # 参照（r）が無いセルは、直前の列の次に置く
        last = col
        cells[col] = _cell_text(cell, shared)
    width = max(cells) if cells else 0
    return [cells.get(i, "") for i in range(1, width + 1)]


def _cell_text(cell, shared):
    # {"責務":{"_cell_text":"一つのセルの値を文字にする"},
    #  "処理":["t=s なら共有文字列の添字として引く","t=inlineStr なら <is> の中の <t> の文字を連結する","それ以外は <v> の文字（無ければ空文字）を使う"],
    #  "引数":{"cell":"<c> 要素","shared":"共有文字列の並び"},"戻り値":{"text":"セルの値の文字"},
    #  "エラー":"共有文字列の添字が範囲外・数でない時は ValueError",
    #  "副作用":{"ファイル":"なし"}}
    kind = cell.get("t")
    if kind == "inlineStr":
        inline = cell.find(SS_NS + "is")
        return "" if inline is None else "".join(t.text or "" for t in inline.iter(SS_NS + "t"))
    value = cell.find(SS_NS + "v")
    text = "" if value is None or value.text is None else value.text
    if kind == "s":
        try:
            index = int(text)
        except ValueError as e:
            raise ValueError(f".xlsx の共有文字列の添字が数ではありません: {text!r}") from e
        if not 0 <= index < len(shared):
            raise ValueError(f".xlsx の共有文字列の添字が範囲外です: {index}")
        return shared[index]
    return text


def _column_index(ref):
    # {"責務":{"_column_index":"セル参照（B3 など）の英字の部分を列番号（A=1）にする"},
    #  "処理":["先頭の英字だけを取る","英字を 26 進数として数にする"],
    #  "引数":{"ref":"セル参照の文字（None も可）"},"戻り値":{"col":"列番号（1 から）。英字が無ければ None"},
    #  "副作用":{"ファイル":"なし"}}
    match = re.match(r"[A-Za-z]+", ref or "")
    if not match:
        return None
    number = 0
    for ch in match.group().upper():
        number = number * 26 + (ord(ch) - ord("A") + 1)
    return number


def _parse_xml(data):
    # {"責務":{"_parse_xml":"XML の部品を木にする。DTD を含むものは拒否する（外部の実体は解決しない）"},
    #  "処理":["<!DOCTYPE を含むなら拒否する","標準の ElementTree で読む"],
    #  "引数":{"data":"XML のバイト列"},"戻り値":{"root":"根の要素"},
    #  "エラー":"DTD を含む・XML が壊れている時は ValueError",
    #  "副作用":{"ファイル":"なし"}}
    if b"<!DOCTYPE" in data:
        raise ValueError(".xlsx の XML に DTD は使えません")
    try:
        return ET.fromstring(data)
    except ET.ParseError as e:
        raise ValueError(f".xlsx の XML が壊れています: {e}") from e


def folder_kind(kind):
    # {"責務":{"folder_kind":"拡張子の種類を、学習フォルダの種類の絞り込みで使う種類に直す（PDF と Word は text として扱う）"},
    #  "処理":["pdf と docx は text にする","それ以外（None を含む）はそのまま返す"],
    #  "引数":{"kind":"accepted_kind の戻り値（None も可）"},
    #  "戻り値":{"kind":"絞り込みに使う種類"},
    #  "副作用":{"ファイル":"なし"}}
    return "text" if kind in ("pdf", "docx") else kind


def _pdf_text(raw):
    # {"責務":{"_pdf_text":"テキストを含む単純な PDF から、表示された文字を取り出す（標準ライブラリの zlib と正規表現だけを使う）"},
    #  "処理":["%PDF で始まらなければ拒否する","/Encrypt を含めば拒否する（暗号化は非対応）","stream から endstream までの中身を順に見る","辞書の /Filter が /FlateDecode のものだけを zlib で展開する（展開に失敗したものは飛ばす）","展開した命令から文字を取る（_pdf_content_lines）","取れた行を改行で結ぶ（最後の改行は付けない）"],
    #  "引数":{"raw":"PDF ファイルのバイト列"},
    #  "戻り値":{"text":"取れた文字を改行で結んだ文字列"},
    #  "エラー":"%PDF で始まらない・暗号化されている・文字が一つも取れない（画像だけ・スキャンなど）時は ValueError",
    #  "副作用":{"ファイル":"なし"}}
    if not raw.startswith(b"%PDF"):
        raise ValueError("PDF ではありません（%PDF で始まっていません）")
    if b"/Encrypt" in raw:
        raise ValueError("暗号化された PDF は読めません")
    lines = []
    for m in PDF_STREAM.finditer(raw):
        if not _pdf_is_flate(raw, m.start()):
            continue  # FlateDecode 以外の中身は読まない（無圧縮も含む）
        try:
            # 展開の大きさに上限をかける。上限を超えた分は読まずに捨てる（zlib の爆弾対策）
            content = zlib.decompressobj().decompress(m.group(1), MAX_PDF_STREAM_BYTES)
        except zlib.error:
            continue  # 展開できない中身は飛ばす
        lines.extend(_pdf_content_lines(content))
    text = "\n".join(lines)
    if not text.strip():
        raise ValueError("PDF から文字が取れません（画像だけ・スキャンなど）")
    return text


def _pdf_is_flate(raw, start):
    # {"責務":{"_pdf_is_flate":"stream の直前の辞書が FlateDecode による圧縮かを調べる"},
    #  "処理":["stream の直前の一定の範囲を取る","その中で最後の obj から後ろを辞書とみなす（無ければ範囲全体）","辞書に /Filter /FlateDecode があるかを見る"],
    #  "引数":{"raw":"PDF のバイト列","start":"stream キーワードの位置"},
    #  "戻り値":{"flate":"FlateDecode の圧縮なら True"},
    #  "副作用":{"ファイル":"なし"}}
    head = raw[max(0, start - PDF_DICT_WINDOW):start]
    k = head.rfind(b"obj")
    dictionary = head[k:] if k >= 0 else head
    return PDF_FLATE.search(dictionary) is not None


def _pdf_content_lines(content):
    # {"責務":{"_pdf_content_lines":"展開した PDF の命令から、表示された文字を行ごとに取り出す"},
    #  "処理":["文字列 (...) と 16 進の文字列 <...> をオペランドとして集める（配列 [ ... ] の中は配列にまとめる）","Tj は直前の文字列を出す","' と \" は改行してから文字列を出す","TJ は配列の中の文字列を連結して出す","Td・TD・T*・ET で行を区切る","行の文字は UTF-8 として読み、読めないバイトは捨てる（errors=\"ignore\"）"],
    #  "引数":{"content":"展開した content stream のバイト列"},
    #  "戻り値":{"lines":"取れた行の並び（空の行は含めない）"},
    #  "副作用":{"ファイル":"なし"}}
    lines = []
    cur = bytearray()  # いま作っている行のバイト列（UTF-8 は行の終わりでまとめて読む）
    ops = []  # 直前のオペランド（文字列のバイト列、または TJ の配列）
    arr = None  # 配列 [ ... ] の途中の中身（配列の外なら None）

    def flush():
        # 行を一つ確定する。読めない文字は捨て、空なら行にしない
        text = bytes(cur).decode("utf-8", errors="ignore")
        if text:
            lines.append(text)
        cur.clear()

    i, n = 0, len(content)
    while i < n:
        if content[i] == 0x28:  # "(" は文字列の始まり
            s, i = _pdf_string(content, i)
            (ops if arr is None else arr).append(s)
            continue
        m = PDF_TOKEN.match(content, i)
        i = m.end()
        if m.group("arr") == b"[":
            arr = []
        elif m.group("arr") == b"]":
            if arr is not None:
                ops.append(arr)
            arr = None
        elif m.group("hex") is not None:
            (ops if arr is None else arr).append(_pdf_hex(m.group("hex")))
        elif m.group("op") is not None:
            op = m.group("op")
            last = ops[-1] if ops else None
            if op in (b"ET", b"Td", b"TD", b"T*"):
                flush()  # 行の区切り
            elif op in (b"'", b'"'):
                flush()  # 次の行に移ってから文字を出す
                if isinstance(last, bytes):
                    cur.extend(last)
            elif op == b"Tj":
                if isinstance(last, bytes):
                    cur.extend(last)
            elif op == b"TJ":
                if isinstance(last, list):
                    for piece in last:
                        cur.extend(piece)
            ops = []  # 演算子は直前のオペランドを使い切る
    flush()
    return lines


def _pdf_string(content, start):
    # {"責務":{"_pdf_string":"PDF の文字列 (...) を読み、中のバイト列にする（入れ子の括弧と \\ のエスケープを解く）"},
    #  "処理":["開きの括弧の深さを数え、閉じて深さが 0 になるまで読む","\\n \\r \\t \\b \\f \\( \\) \\\\ を 1 字に直す","\\ddd は 8 進数（最大 3 桁）として 1 バイトにする","行の継続（\\ の後の改行）は捨てる","それ以外の \\ の後の字はそのまま使う"],
    #  "引数":{"content":"命令のバイト列","start":"開きの括弧 ( の位置"},
    #  "戻り値":{"value":"解いたバイト列","end":"閉じの括弧の次の位置（閉じが無ければ末尾）"},
    #  "副作用":{"ファイル":"なし"}}
    out = bytearray()
    depth = 1  # 開きの括弧の分
    i, n = start + 1, len(content)
    while i < n:
        c = content[i]
        if c == 0x5C:  # バックスラッシュのエスケープ
            i += 1
            if i >= n:
                break
            e = content[i]
            if e in PDF_ESCAPES:
                out.append(PDF_ESCAPES[e])
                i += 1
            elif 0x30 <= e <= 0x37:  # 8 進数（最大 3 桁）
                j = i
                while j < n and j < i + 3 and 0x30 <= content[j] <= 0x37:
                    j += 1
                out.append(int(content[i:j].decode("ascii"), 8) & 0xFF)
                i = j
            elif e == 0x0D:  # 行の継続（CR LF も LF も捨てる）
                i += 2 if i + 1 < n and content[i + 1] == 0x0A else 1
            elif e == 0x0A:
                i += 1
            else:
                out.append(e)  # 知らないエスケープは字をそのまま使う
                i += 1
            continue
        if c == 0x28:
            depth += 1
        elif c == 0x29:
            depth -= 1
            if depth == 0:
                return bytes(out), i + 1
        out.append(c)
        i += 1
    return bytes(out), n


def _pdf_hex(tok):
    # {"責務":{"_pdf_hex":"16 進の文字列 <...> を、中のバイト列にする"},
    #  "処理":["両端の < > と空白を取る","桁数が奇数なら末尾に 0 を足す","16 進として読む"],
    #  "引数":{"tok":"<...> の形の字句（バイト列）"},
    #  "戻り値":{"value":"解いたバイト列"},
    #  "エラー":"16 進として読めない字は ValueError（字句の表の形で既に絞っているので通常は起きない）",
    #  "副作用":{"ファイル":"なし"}}
    digits = re.sub(rb"\s", b"", tok[1:-1])
    if len(digits) % 2:
        digits += b"0"
    return bytes.fromhex(digits.decode("ascii"))
