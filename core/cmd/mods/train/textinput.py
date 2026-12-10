# 学習データのフォルダに入れる、Markdown とコードのファイルの扱い（U265）。
# 拡張子ごとに種類を決め、文字コードと改行を揃えるが、見出し・コードブロック・字下げ（インデント）は変えない。
# {"責務":{"module":"拡張子から種類（text・markdown・code）を決め、読んだバイト列を学習用に揃える"},
#  "処理":["拡張子が学習に使える種類か調べる","text は中身を変えない（既存の成果物の大きさと一致させる）","markdown と code は BOM と CRLF を取り、コードブロックの中は行末の空白も残す"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import re

# 拡張子 → 種類。ここに無い拡張子は学習データに含めない
KINDS = {
    ".txt": "text",
    ".md": "markdown", ".markdown": "markdown",
    ".py": "code", ".go": "code", ".js": "code", ".ts": "code", ".c": "code", ".h": "code",
    ".java": "code", ".rs": "code", ".sh": "code", ".rb": "code", ".sql": "code",
}
FENCE = re.compile(r"^\s*(```|~~~)")


def accepted_kind(name):
    # {"責務":{"accepted_kind":"ファイル名から学習に使う種類を返す（使わない拡張子は None）"},
    #  "引数":{"name":"ファイル名（相対パスでもよい）"},"戻り値":{"kind":"text・markdown・code のどれか、または None"}}
    dot = name.rfind(".")
    if dot < 0:
        return None
    return KINDS.get(name[dot:].lower())


def normalize(raw, kind):
    # {"責務":{"normalize":"読んだバイト列を、種類に合わせて学習用に揃える"},
    #  "処理":["text はそのまま返す","BOM を取り、CRLF を LF にする","markdown は、コードブロックの外の行末の空白だけを取る。コードブロックの中は変えない","code は行末の空白を取り、字下げは変えない"],
    #  "引数":{"raw":"ファイルのバイト列","kind":"text・markdown・code"},"戻り値":{"data":"揃えたバイト列"},
    #  "エラー":"UTF-8 でない場合は UnicodeDecodeError（呼び出し側で入力の誤りにする）"}
    if kind == "text":
        return raw
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]  # UTF-8 の BOM を取る
    text = raw.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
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
