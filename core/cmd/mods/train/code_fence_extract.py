# 判断: 囲みは ``` と ~~~ の3個以上とし、閉じは同じ記号で開きと同じ長さ以上、行頭の空白は3つまで、言語名は情報文字列の最初の語（無ければ空文字）、閉じられない囲みは末尾までを本文として closed を false にする。


# {
#   "責務": { "_open_fence": "1行が囲みの開始行かを判定し、囲みの情報を返す" },
#   "処理": [
#     "行頭の空白が3つまでか調べる",
#     "行頭が3個以上の ` または ~ か調べる",
#     "` の囲みで情報文字列に ` があれば囲みではないとする",
#     "情報文字列の最初の語を言語名にする"
#   ],
#   "引数": { "line": "検査する1行" },
#   "戻り値": { "result": "{ \"fence\": 囲みの記号列, \"lang\": 言語名, \"lines\": [] } か、囲みでなければ None" },
#   "補足": ["囲みの記号列は開始行のものをそのまま保持する"]
# }
def _open_fence(line):
    # 行頭の空白が4つ以上ならコードブロックの開始ではない
    indent = len(line) - len(line.lstrip(" "))
    if indent > 3:
        return None
    body = line.lstrip(" ")
    if not body or body[0] not in "`~":
        return None
    char = body[0]
    # 同じ記号が続く長さを数える
    run = len(body) - len(body.lstrip(char))
    if run < 3:
        return None
    info = body[run:].strip()
    # バッククォートの囲みは、情報文字列に ` を含めない
    if char == "`" and "`" in info:
        return None
    words = info.split()
    return {"fence": char * run, "lang": words[0] if words else "", "lines": []}


# {
#   "責務": { "_is_closing": "1行が開いている囲みを閉じる行かを判定する" },
#   "処理": [
#     "行頭の空白が3つまでか調べる",
#     "行末の空白を除いて、同じ記号だけでできているか調べる",
#     "開きと同じ長さ以上か調べる"
#   ],
#   "引数": {
#     "line": "検査する1行",
#     "fence": "開いている囲みの記号列"
#   },
#   "戻り値": { "result": "閉じる行なら true、そうでなければ false" }
# }
def _is_closing(line, fence):
    indent = len(line) - len(line.lstrip(" "))
    if indent > 3:
        return False
    body = line.strip()
    # 記号だけで、開きと同じ記号・同じ長さ以上なら閉じ
    return bool(body) and set(body) == {fence[0]} and len(body) >= len(fence)


# {
#   "責務": { "code_fence_extract": "Markdown からコードブロックを取り出し、言語名と本文の列にする" },
#   "処理": [
#     "入力が文字列か検査する",
#     "行ごとに、囲みの外なら開始行を探す",
#     "囲みの中なら閉じ行まで本文に集める",
#     "末尾まで閉じられなければ closed を false にして残りを本文にする"
#   ],
#   "引数": { "markdown": "Markdown の文字列" },
#   "戻り値": { "result": "{ \"blocks\": [ { \"lang\": 言語名, \"body\": 本文, \"closed\": 真偽値 } ] } の辞書" },
#   "エラー": { "TypeError": "markdown が文字列でない" },
#   "補足": ["囲みの外の文字は無視する", "本文は改行で結び、末尾の改行は含めない"]
# }
def code_fence_extract(markdown):
    # 型の検査
    if not isinstance(markdown, str):
        raise TypeError("markdown は文字列である必要があります")
    blocks = []
    # 開いている囲みの状態。囲みの外なら None
    current = None
    for line in markdown.splitlines():
        if current is None:
            # 囲みの外では開始行だけを探す
            current = _open_fence(line)
            continue
        if _is_closing(line, current["fence"]):
            blocks.append({"lang": current["lang"], "body": "\n".join(current["lines"]), "closed": True})
            current = None
        else:
            current["lines"].append(line)
    # 閉じられないまま末尾に来た囲みは、closed を false にして残す
    if current is not None:
        blocks.append({"lang": current["lang"], "body": "\n".join(current["lines"]), "closed": False})
    return {"blocks": blocks}
