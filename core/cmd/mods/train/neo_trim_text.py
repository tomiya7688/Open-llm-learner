# 判断: 各行の末尾の空白（全角空白を含む）を取り除き、末尾の空行は全て除く。改行は「\n」に統一し、結果の末尾には改行を付けない。空文字や空白だけの入力は空文字を返す。str 以外は TypeError とする。
# {"責務": "各行の末尾の空白と末尾の空行を取り除き、改行を LF に統一する", "処理": "型を検査し、改行を LF にそろえ、行ごとに右側を削り、後ろから空行を除いて結合する", "引数": {"text": "整形する文字列"}, "戻り値": "整形後の str。末尾に改行は付かない", "エラー": {"TypeError": "text が str でない"}}
def trim_text(text: str) -> str:
    # 型が違う時は内容を推測せず、そのまま知らせる
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    # 先に改行を LF に統一する。順序を逆にすると CRLF が二つの改行に数えられてしまう
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    # 行ごとに右側の空白を取り除く。先頭の字下げは意味を持つ場合があるので残す
    lines = [line.rstrip() for line in normalized.split("\n")]
    # 末尾の空行（削った結果が空になった行）を後ろから順に除く
    # 途中の空行は文章の区切りなので残す
    while lines and lines[-1] == "":
        lines.pop()
    # 末尾に改行を付けない。空の入力は [""] → [] となり、結果は空文字になる
    return "\n".join(lines)
