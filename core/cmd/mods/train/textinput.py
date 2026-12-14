# 学習データのフォルダに入れる、Markdown とコードのファイルの扱い（U265）。
# 拡張子ごとに種類を決め、文字コードと改行を揃えるが、見出し・コードブロック・字下げ（インデント）は変えない。
# {"責務":{"module":"拡張子から種類（text・markdown・code・subtitle）を決め、読んだバイト列を学習用に揃える"},
#  "処理":["拡張子が学習に使える種類か調べる","text は中身を変えない（既存の成果物の大きさと一致させる）","markdown と code は BOM と CRLF を取り、コードブロックの中は行末の空白も残す"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import re

# 拡張子 → 種類。ここに無い拡張子は学習データに含めない
KINDS = {
    ".txt": "text",
    ".csv": "text",  # 表計算の CSV は中身を変えずに text として読む（U1602）
    ".srt": "subtitle", ".vtt": "subtitle",  # 字幕は本文だけを残す（U1601）
    ".md": "markdown", ".markdown": "markdown",
    ".py": "code", ".go": "code", ".js": "code", ".ts": "code", ".c": "code", ".h": "code",
    ".java": "code", ".rs": "code", ".sh": "code", ".rb": "code", ".sql": "code",
}
FENCE = re.compile(r"^\s*(```|~~~)")
CUE_NUMBER = re.compile(r"^\d+$")  # 字幕の番号だけの行
TAG = re.compile(r"<[^>]*>")  # 字幕の HTML 風のタグ（<i>、</i>、<c.color> など）


def accepted_kind(name):
    # {"責務":{"accepted_kind":"ファイル名から学習に使う種類を返す（使わない拡張子は None）"},
    #  "引数":{"name":"ファイル名（相対パスでもよい）"},"戻り値":{"kind":"text・markdown・code のどれか、または None"}}
    dot = name.rfind(".")
    if dot < 0:
        return None
    return KINDS.get(name[dot:].lower())


def normalize(raw, kind):
    # {"責務":{"normalize":"読んだバイト列を、種類に合わせて学習用に揃える"},
    #  "処理":["text はそのまま返す","BOM を取り、CRLF を LF にする","markdown は、コードブロックの外の行末の空白だけを取る。コードブロックの中は変えない","code は行末の空白を取り、字下げは変えない","subtitle は時刻・番号・WEBVTT・NOTE・タグを除き、本文の行だけを改行で結ぶ"],
    #  "引数":{"raw":"ファイルのバイト列","kind":"text・markdown・code・subtitle"},"戻り値":{"data":"揃えたバイト列"},
    #  "エラー":"UTF-8 でない場合は UnicodeDecodeError（呼び出し側で入力の誤りにする）"}
    if kind == "text":
        return raw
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
