# データセットの正規化（U520）。改行・空白の正規化、重複の除去、不正行の除外を行う。
# {"責務":{"module":"行単位のデータを学習用に揃える。textinput.normalize（BOM と CRLF）とは別に、行の中身を扱う"},
#  "処理":["改行を LF にそろえる","行内の空白を整える","不正行（空・制御文字・長すぎ）を除く","重複行を除く","件数の内訳を返す"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import re
import unicodedata

MAX_LINE_CHARS = 100000
_WS = re.compile(r"[ \t　 ]+")


# {"責務":{"normalize_line":"一行の空白を整える"},
#  "処理":["NFC にそろえる","全角空白・NBSP・タブを半角空白一つにまとめる","collapse が偽なら連続空白はそのまま、行頭行末だけ取る"],
#  "引数":{"line":"一行の文字列","collapse":"連続する空白を一つにまとめるか"},"戻り値":"整えた行"}
def normalize_line(line, collapse=True):
    line = unicodedata.normalize("NFC", line)
    if collapse:
        line = _WS.sub(" ", line)
    return line.strip()


# {"責務":{"is_invalid":"不正行の理由を返す（正常なら None）"},
#  "引数":{"line":"整えた後の行","max_chars":"最大の文字数"},"戻り値":"理由（empty・control・too_long）または None"}
def is_invalid(line, max_chars=MAX_LINE_CHARS):
    if not line:
        return "empty"
    if len(line) > max_chars:
        return "too_long"
    for ch in line:
        if ch == "�" or (unicodedata.category(ch) == "Cc"):
            return "control"
    return None


# {"責務":{"normalize_lines":"行の列を正規化し、重複と不正行を除いて返す"},
#  "処理":["各行を normalize_line で整える","不正行を数えて除く","dedupe が真なら初出の順を保って重複を除く"],
#  "引数":{"lines":"文字列の列","dedupe":"重複を除くか","collapse":"空白をまとめるか","max_chars":"最大文字数"},
#  "戻り値":"(行のリスト, 内訳の辞書 total・kept・duplicates・invalid)"}
def normalize_lines(lines, dedupe=True, collapse=True, max_chars=MAX_LINE_CHARS):
    out, seen = [], set()
    stats = {"total": 0, "kept": 0, "duplicates": 0, "invalid": {"empty": 0, "control": 0, "too_long": 0}}
    for raw in lines:
        stats["total"] += 1
        line = normalize_line(raw, collapse)
        bad = is_invalid(line, max_chars)
        if bad:
            stats["invalid"][bad] += 1
            continue
        if dedupe:
            if line in seen:
                stats["duplicates"] += 1
                continue
            seen.add(line)
        out.append(line)
    stats["kept"] = len(out)
    return out, stats


# {"責務":{"normalize_text":"文字列全体を正規化して、改行区切りの文字列で返す"},
#  "引数":{"text":"文字列","kwargs":"normalize_lines と同じ"},"戻り値":"(文字列, 内訳)"}
def normalize_text(text, **kwargs):
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    out, stats = normalize_lines(lines, **kwargs)
    return "\n".join(out) + ("\n" if out else ""), stats
