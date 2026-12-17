# 判断: 見出しは 1 件以上必要とし、空の見出しは ValueError とする。行の列数が見出しと違えば ValueError。セル内のパイプは区切りと衝突しないようエスケープし、改行は空白にして表が崩れないようにする。既存のバックスラッシュは変更しない。行が 0 件なら見出しと区切り行だけの表を返す。


# {"責務": "見出しと行から Markdown の表の文字列を作る", "処理": "外側と各要素の型、見出しの件数、各行の列数を検査し、見出し・区切り行・各行を縦棒で囲んで改行でつなぐ。各セルはパイプのエスケープと改行の空白化を行う", "引数": {"headers": "見出しの str のリスト。1 件以上", "rows": "行のリスト。各行は headers と同じ件数の str のリスト。0 件でもよい"}, "戻り値": "Markdown の表の文字列。行は改行で区切り、末尾に改行はない", "エラー": {"TypeError": "headers や rows、行、セルの型が正しくない（文字列を 1 文字ずつ扱う誤りも含む）", "ValueError": "headers が空、または行の列数が見出しと違う"}}
def neo_markdown_table_text(headers: list[str], rows: list[list[str]]) -> str:
    # 外側の型を確認する。str を渡された時に 1 文字ずつ列として扱ってしまう誤りを防ぐため
    if not isinstance(headers, list) or not isinstance(rows, list):
        raise TypeError("headers と rows は list で指定してください")
    if any(not isinstance(h, str) for h in headers):
        raise TypeError("headers の要素は str で指定してください")
    # 見出しが無い表は Markdown として成立しないので拒否する
    if len(headers) == 0:
        raise ValueError("headers は 1 件以上必要です")
    # 見出し行と、見出しの列数に合わせた区切り行を先に作る
    lines = [_row_line(headers)]
    lines.append("| " + " | ".join("---" for _ in headers) + " |")
    # 各行を順に検査しながら表の行を足す
    for row in rows:
        if not isinstance(row, list) or any(not isinstance(c, str) for c in row):
            raise TypeError("rows の各行は str のリストで指定してください")
        # 列数が違う行は表の形を壊すので、見出しと一致しなければ拒否する
        if len(row) != len(headers):
            raise ValueError("行の列数が headers と一致しません")
        lines.append(_row_line(row))
    # 行が 0 件でも見出しと区切り行だけで表として有効になる
    return "\n".join(lines)


def _row_line(cells: list[str]) -> str:
    # 各セルを整形してから縦棒で囲む。セルの数は呼び出し側で揃えてある
    escaped = [_escape_cell(c) for c in cells]
    return "| " + " | ".join(escaped) + " |"


def _escape_cell(cell: str) -> str:
    # 改行は表の行を分けてしまうので空白 1 つにする。CRLF は 2 つにならないよう先に処理する
    flat = cell.replace("\r\n", " ")
    flat = flat.replace("\r", " ").replace("\n", " ")
    # パイプは列の区切りと衝突するため、直前にバックスラッシュを付けてエスケープする
    return flat.replace("|", "\\|")
