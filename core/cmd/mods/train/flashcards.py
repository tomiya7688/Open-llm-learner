# U3103 単語帳の読み書き（CSV の表と、表が正しいかの検査）。標準の csv のみを使う。
import csv
import io


# 見出しの名前
_HEADER_FRONT = "表"
_HEADER_BACK = "裏"
_HEADER_NOTE = "メモ"


# {
#   "責務": {"_cell": "行から指定した列の値を前後の空白を除いて取り出す"},
#   "処理": ["列の位置が行の長さを超えていれば空文字を返す", "値の前後の空白を除く"],
#   "引数": {"row": "CSV の 1 行（文字列の列）", "index": "取り出す列の位置（0 始まり）"},
#   "戻り値": {"value": "前後の空白を除いた値。無ければ空文字"},
#   "エラー": {},
#   "補足": ["行の末尾が省略されている CSV にも対応する"]
# }
def _cell(row, index):
    # 行が短く、その列が無ければ空として扱う
    if index >= len(row):
        return ""
    return row[index].strip()


# {
#   "責務": {"_text_of": "単語帳のカードの項目を文字列として取り出す"},
#   "処理": ["項目が無ければ空文字にする", "None は空文字にする", "文字列でなければ拒否する"],
#   "引数": {"card": "カードの dict", "key": "取り出す項目名（front・back・note）"},
#   "戻り値": {"text": "項目の文字列"},
#   "エラー": {"ValueError": "項目が文字列でも None でもない"}
# }
def _text_of(card, key):
    value = card.get(key, "")
    # 無い項目や None は空の欄として扱う
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError("カードの項目は文字列である必要があります")
    return value


# {
#   "責務": {"parse_flashcards_csv": "CSV の文字列から単語帳のカードと不備の行を取り出す"},
#   "処理": ["text が文字列かを検査する", "見出し行を読み、表と裏の位置を探す", "表と裏の見出しが無ければ拒否する", "メモの見出しは任意として位置を探す", "データ行を順に読み、表か裏が空の行は不備にする", "正しい行は表・裏・メモの dict にする"],
#   "引数": {"text": "CSV の文字列。1 行目は見出し（表, 裏 必須、メモ 任意）"},
#   "戻り値": {"cards": "[{front, back, note}] の列", "problems": "[{line, reason}] の列。line は 1 始まりの物理行番号で、見出しが 1 行目"},
#   "エラー": {"ValueError": "text が文字列でない、見出しが無い、表か裏の見出しが無い"},
#   "補足": ["各項目は前後の空白を除いて扱う", "引用符の中の改行は 1 つのレコードとして扱う", "行番号は csv の line_num を使い、複数行のレコードでも見出しからの物理行で数える"]
# }
def parse_flashcards_csv(text):
    # 文字列以外は CSV として読めない
    if not isinstance(text, str):
        raise ValueError("CSV は文字列で指定してください")
    # 改行の変換を止めて、csv に行をそのまま渡す
    reader = csv.reader(io.StringIO(text, newline=""))
    # 見出し行を読む。無ければ単語帳として扱えない
    try:
        header = next(reader)
    except StopIteration:
        raise ValueError("見出し行がありません")
    # BOM（Excel などが付ける目印）を外して、前後の空白を除く
    names = [cell.replace("﻿", "").strip() for cell in header]
    # 表と裏は必須の見出し
    if _HEADER_FRONT not in names or _HEADER_BACK not in names:
        raise ValueError("見出しに「表」と「裏」が必要です")
    index_front = names.index(_HEADER_FRONT)
    index_back = names.index(_HEADER_BACK)
    # メモは任意の見出し。無ければ空のメモにする
    index_note = names.index(_HEADER_NOTE) if _HEADER_NOTE in names else None

    cards = []
    problems = []
    while True:
        # 次のレコードの先頭行番号は、読んだ行数に 1 を足したもの
        start_line = reader.line_num + 1
        try:
            row = next(reader)
        except StopIteration:
            break
        front = _cell(row, index_front)
        back = _cell(row, index_back)
        # 表か裏が空の行は不備として記録する
        if front == "" or back == "":
            if front == "" and back == "":
                reason = "表と裏が空です"
            elif front == "":
                reason = "表が空です"
            else:
                reason = "裏が空です"
            problems.append({"line": start_line, "reason": reason})
            continue
        note = _cell(row, index_note) if index_note is not None else ""
        cards.append({"front": front, "back": back, "note": note})
    return {"cards": cards, "problems": problems}


# {
#   "責務": {"write_flashcards_csv": "単語帳のカードを表・裏・メモの見出しの CSV 文字列にする"},
#   "処理": ["cards が列かを検査する", "見出し行（表,裏,メモ）を書く", "各カードが dict かを検査する", "各項目を文字列にして 1 行ずつ書く", "改行と引用符は csv の規則で囲んで書く"],
#   "引数": {"cards": "[{front, back, note}] の列。note は省略してよい"},
#   "戻り値": {"csv_text": "見出し付きの CSV の文字列。改行は LF"},
#   "エラー": {"ValueError": "cards が列でない、カードが dict でない、項目が文字列でない"},
#   "補足": ["parse_flashcards_csv で読み直せる形で書く", "項目の前後の空白は読み直すと除かれる"]
# }
def write_flashcards_csv(cards):
    # カードの列でなければ書けない
    if not isinstance(cards, (list, tuple)):
        raise ValueError("カードは列で指定してください")
    buffer = io.StringIO(newline="")
    # 行末は LF にして、読みやすい形にする
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow([_HEADER_FRONT, _HEADER_BACK, _HEADER_NOTE])
    for card in cards:
        if not isinstance(card, dict):
            raise ValueError("カードは dict である必要があります")
        # 改行や引用符を含む項目は csv の規則で囲まれる
        writer.writerow([_text_of(card, "front"), _text_of(card, "back"), _text_of(card, "note")])
    return buffer.getvalue()
