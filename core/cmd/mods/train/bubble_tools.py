# 縦書きの吹き出し（U2703）。台詞を、指定した文字数の高さの縦の列に分ける。
# 文字の並べ方だけを純粋に計算する。標準ライブラリだけを使う。
# {"責務":{"module":"台詞を縦の列に分け、行頭禁則の文字を直前の列に寄せる"},
#  "処理":["_check_rows: 列の高さを検査する","_split_line: 改行で区切られた 1 行を列に分け、行頭禁則を寄せる","layout_vertical: 台詞全体を列の配列にする"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}

# 行頭に来てはいけない文字（句読点・閉じ括弧・長音・小書きの仮名など）。直前の列に寄せる
_HEAD_KINSOKU = set("、。，．・：；！？」』）】〕〉》ー々ゝゞぁぃぅぇぉっゃゅょ!?)]}")


# {"責務":{"_check_rows":"列の高さ（文字数）が 2 以上の int かを検査する"},
#  "処理":["bool を拒否する","int でない値を拒否する","2 未満を拒否する"],
#  "引数":{"rows":"列の高さ（文字数）"},
#  "戻り値":"なし（問題があれば例外）",
#  "エラー":{"ValueError":"int でない・bool・2 未満の場合"}}
def _check_rows(rows):
    # bool は int の一種だが、高さとしては意味がないので拒否する
    if isinstance(rows, bool) or not isinstance(rows, int):
        raise ValueError("rows は整数で指定してください")
    if rows < 2:
        raise ValueError("rows は 2 以上で指定してください")


# {"責務":{"_split_line":"改行で区切られた 1 行を、高さ rows の列に分ける"},
#  "処理":["文字を順に読み、列の高さを超えたら次の列へ移す","行頭禁則の文字は、列が空でなければ直前の列の末尾に寄せる（列の高さを 1 文字超えてもよい）"],
#  "引数":{"line":"改行を含まない 1 行の文字列（空でもよい）","rows":"列の高さ（検査済み）"},
#  "戻り値":"列の文字列の list（読む順）。空の行は空の list",
#  "エラー":{},
#  "補足":"行頭禁則の文字が行の先頭に来たときは、寄せる列が無いので先頭の列に残す。"}
def _split_line(line, rows):
    cols = []
    cur = ""
    for ch in line:
        if cur and ch in _HEAD_KINSOKU:
            # 行頭禁則の文字は、現在の列（満杯でも）の末尾に寄せて次の列へ送らない
            cur += ch
            continue
        if len(cur) >= rows:
            cols.append(cur)
            cur = ""
        cur += ch
    if cur:
        cols.append(cur)
    return cols


# {"責務":{"layout_vertical":"台詞を縦の吹き出しの列に分け、右から左へ読む順の列の配列を返す"},
#  "処理":["text が文字列であることと rows を検査する","改行で行に分け、空でない行ごとに _split_line で列にする","列を出現順（右から左へ読む順）に集める"],
#  "引数":{"text":"台詞の文字列。改行は強制の区切り","rows":"1 列の高さ（文字数、2 以上）"},
#  "戻り値":"列の文字列の list。先頭が右端の列。text が空なら []",
#  "エラー":{"ValueError":"text が文字列でない・rows が 2 未満または整数でない場合"},
#  "補足":"空の行（連続した改行）は列を作らない。列の高さは rows だが、行頭禁則の文字だけは列の末尾に 1 つ以上はみ出す（ぶら下げ）。"}
def layout_vertical(text, rows):
    if not isinstance(text, str):
        raise ValueError("text は文字列で指定してください")
    _check_rows(rows)

    columns = []
    for line in text.split("\n"):
        if not line:
            # 空の行は列を作らない
            continue
        columns.extend(_split_line(line, rows))
    return columns
