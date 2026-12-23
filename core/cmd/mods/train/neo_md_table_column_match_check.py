# Markdown のパイプ表について、各行のセル数が見出し行と揃っているか、2行目が区切り行かを検査する。

# {"責務":"1行のセル数を数える","処理":["前後の空白を除く","先頭のパイプが有れば外す","末尾のパイプが有れば外す","残りをパイプで分割した個数を返す"],"引数":{"line":"パイプ表の1行（str）"},"戻り値":{"型":"int","内容":"セル数（空の行は1と数える）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"補足":"str 以外は呼び出し側で除くこと"}}
def _count_cells(line: str) -> int:
    # 前後の空白を除く
    body = line.strip()
    # 先頭の区切りの パイプ を1つ外す
    if body.startswith("|"):
        body = body[1:]
    # 末尾の区切りの パイプ を1つ外す
    if body.endswith("|"):
        body = body[:-1]
    # 残りを パイプ で分割した数がセル数になる
    return len(body.split("|"))


# 区切り行に使ってよい文字（ハイフン、コロン、空白、パイプ、タブ）
_SEPARATOR_CHARS = set("-:| \t")


# {"責務":"1行が区切り行（--- と : と空白と パイプ だけ）かを判定する","処理":["前後の空白を除く","空なら False にする","使ってよい文字以外が有れば False にする","ハイフンが1つも無ければ False にする","それ以外は True にする"],"引数":{"line":"判定する1行（str）"},"戻り値":{"型":"bool","内容":"区切り行なら True"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"補足":"例外は出さない"}}
def _is_separator(line: str) -> bool:
    # 前後の空白を除く
    body = line.strip()
    # 空の行は区切り行ではない
    if not body:
        return False
    # 使ってよい文字以外が1つでもあれば区切り行ではない
    if any(ch not in _SEPARATOR_CHARS for ch in body):
        return False
    # ハイフンが無い行は区切りとして扱わない
    return "-" in body


# {"責務":"Markdown のパイプ表の列数（セル数）が見出しと揃っているか、2行目が区切り行かを検査する","処理":["lines が list でなければ TypeError にする","各要素が str か確かめ、違えば ValueError にする","空の一覧なら ok True と columns None を返す","1行目のセル数を見出しの列数にする","行が1つだけなら区切り行が無いと problems に書く","2行目が区切り行でなければ problems に書く","2行目以降の全行のセル数を見出しと比べ、違えば行番号（1始まり）つきで problems に書く","problems が空なら ok True にする"],"引数":{"lines":"表の1行ずつの str の一覧（1行目が見出し、2行目が区切り行）"},"戻り値":{"型":"dict","内容":"ok（bool）、columns（int または、空の一覧の時 None）、problems（list[str]）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"lines が list でない時","ValueError":"要素に str でないものが有る時"},"補足":"区切り行のセル数も見出しと比べる。行番号は1始まりで、問題の説明に書く"}
def neo_md_table_column_match_check(lines: list) -> dict:
    # 一覧でなければ型違いとして扱う
    if not isinstance(lines, list):
        raise TypeError("lines は list にしてください: %s" % type(lines).__name__)
    # 要素が str でなければ、行番号を付けて ValueError にする
    for index, line in enumerate(lines, start=1):
        if not isinstance(line, str):
            raise ValueError("%d 行目が str ではありません: %s" % (index, type(line).__name__))
    # 行が無ければ検査する対象が無いので ok とする
    if not lines:
        return {"ok": True, "columns": None, "problems": []}

    # 1行目の見出しのセル数を列数とする
    header_count = _count_cells(lines[0])
    problems = []

    # 区切り行が無い（見出しだけ）場合は問題とする
    if len(lines) < 2:
        problems.append("1行目の見出しの後に区切り行がありません")
    # 2行目が区切り行でなければ問題とする
    elif not _is_separator(lines[1]):
        problems.append("2行目が区切り行（--- と : と空白と | だけ）ではありません")

    # 2行目以降の全行のセル数を見出しと比べ、違えば行番号つきで書く
    for index, line in enumerate(lines[1:], start=2):
        count = _count_cells(line)
        if count != header_count:
            problems.append(
                "%d行目のセル数は %d で、見出しの %d と一致しません" % (index, count, header_count)
            )

    # 問題が無ければ ok とする
    return {"ok": not problems, "columns": header_count, "problems": problems}
