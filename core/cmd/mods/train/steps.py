# 手順の一歩ずつの表示（U1916）。手順の文章を、番号付きの行または空行で区切った段落ごとに一歩に分ける。
# {"責務":{"module":"手順文を一歩ずつの {no, text} の一覧にする。外部依存は標準ライブラリ（re）のみ"},
#  "副作用":{"ファイル":"なし"},"エラー":{"TypeError":"文字列以外を渡した時"}}
import re


# 番号付きの行の形（例: "1. ", "2) ", "3、"）を表す正規表現。番号の後ろは区切りの記号と空白を必要とし、"3.5" のような小数を番号と誤認しない。
_NUMBERED_LINE = re.compile(r"^\s*(\d{1,4})(?:[.)]\s+|、\s*)(.*)$")

# 空行（空白だけの行を含む）で段落を区切る正規表現。
_BLANK_LINE = re.compile(r"^\s*$")


# 手順の文章を一歩ずつの一覧にする。番号付きの行があれば、その番号を一歩の no とする。無ければ空行で区切った段落ごとに一歩にする。
# {"責務":{"split_steps":"手順文を一歩ずつの {no, text} の一覧にする"},
#  "処理":["空の入力なら空の一覧を返す","番号付きの行が一つも無ければ空行で区切った段落ごとに一歩にし、no は 1 から順に振る","番号付きの行があれば、その行から次の番号付きの行の直前までを一歩にする。番号は書かれた値を no にする","番号付きの行より前にある文章は、番号無しの一歩（no は None）にする"],
#  "引数":{"text":"手順の文章（str）"},
#  "戻り値":{"steps":"{no, text} の一覧（list of dict）。no は番号（int）または段落の通し番号（int）、番号無しの前書きは None"},
#  "副作用":{"ファイル":"なし"},"エラー":{"TypeError":"text が str でない時"}}
def split_steps(text):
    if not isinstance(text, str):
        raise TypeError("text は str にしてください")
    # 改行の表記を揃えてから行に分ける
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    # 番号付きの行が一つも無ければ、段落ごとの一歩にする
    if not any(_NUMBERED_LINE.match(line) for line in lines):
        return _split_paragraphs(lines)
    return _split_numbered(lines)


# 行の並びを空行で区切り、段落ごとに {no, text} にする。no は 1 から順に振る。
# {"責務":{"_split_paragraphs":"空行で区切った段落を、通し番号付きの一歩にする"},
#  "処理":["空行の所で段落を切る","段落の前後の空白を除き、空の段落は捨てる"],
#  "引数":{"lines":"改行で分けた行の一覧（list of str）"},
#  "戻り値":{"steps":"{no, text} の一覧（list of dict）"},
#  "副作用":{"ファイル":"なし"},"エラー":{"なし":"入力は呼び出し元で str と確認済み"}}
def _split_paragraphs(lines):
    # 段落を集める一時的な領域。空行に出会うたびに確定させる
    paragraphs = []
    current = []
    for line in lines:
        if _BLANK_LINE.match(line):
            if current:
                paragraphs.append("\n".join(current))
                current = []
        else:
            current.append(line.strip())
    if current:
        paragraphs.append("\n".join(current))
    # 通し番号を 1 から振って返す
    return [{"no": i, "text": p} for i, p in enumerate(paragraphs, start=1)]


# 番号付きの行を一歩の始まりとして、行の並びを {no, text} にする。続きの行は直前の一歩に足す。
# {"責務":{"_split_numbered":"番号付きの行ごとに一歩を作り、続きの行を直前の一歩に足す"},
#  "処理":["番号付きの行に出会うと新しい一歩を始める（番号は int にする）","番号付きでない行は直前の一歩に改行で足す","空行は一歩の区切りとして無視する","最初の番号付きの行より前の文章は、no が None の一歩にする"],
#  "引数":{"lines":"改行で分けた行の一覧（list of str）"},
#  "戻り値":{"steps":"{no, text} の一覧（list of dict）"},
#  "副作用":{"ファイル":"なし"},"エラー":{"なし":"入力は呼び出し元で str と確認済み"}}
def _split_numbered(lines):
    steps = []
    # 今組み立てている一歩の番号と本文。番号付きの行の前は番号 None の前書きとして扱う
    current_no = None
    current_parts = []
    started = False
    for line in lines:
        m = _NUMBERED_LINE.match(line)
        if m:
            # 前の一歩を確定させてから、新しい番号の一歩を始める
            if started and current_parts:
                steps.append({"no": current_no, "text": "\n".join(current_parts).strip()})
            current_no = int(m.group(1))
            current_parts = [m.group(2).strip()]
            started = True
        elif _BLANK_LINE.match(line):
            # 空行は一歩の区切りとして扱い、本文には足さない
            continue
        else:
            # 番号の無い続きの行は、直前の一歩（または前書き）に足す
            current_parts.append(line.strip())
            started = True
    if started and current_parts:
        steps.append({"no": current_no, "text": "\n".join(current_parts).strip()})
    # 空の本文だけの一歩（番号のみの行など）は捨てる
    return [s for s in steps if s["text"]]
