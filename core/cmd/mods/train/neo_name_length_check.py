# 判断: 長さは文字数（len）で数える。1〜64 文字の範囲外と、前後の空白の有無を問題とする。空文字は長さ 0 として範囲外になる。非 str は TypeError とし、問題は例外にせず problems に集める。
# 名前として許す文字数の下限と上限（両端を含む）
MIN_LENGTH = 1
MAX_LENGTH = 64


# {"責務": "名前の文字数と前後の空白を検査し、結果を返す", "処理": "型を確認し、文字数が 1〜64 の範囲か、前後に空白が無いかを調べて問題文を集める", "引数": {"name": "検査する名前の文字列"}, "戻り値": "ok（問題が無ければ True）、length（文字数）、problems（日本語の問題文の一覧）を持つ dict", "エラー": {"TypeError": "name が str でない"}}
def check_name_length(name: str) -> dict:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")

    # 長さは文字数で数える（バイト数ではない）
    length = len(name)
    problems = []
    if length < MIN_LENGTH or length > MAX_LENGTH:
        problems.append(
            f"名前は {MIN_LENGTH}〜{MAX_LENGTH} 文字である必要があります（現在: {length} 文字）"
        )

    # 前後の空白は見えないため、取り除いた結果と比べて判定する
    if name != name.strip():
        problems.append("名前の前後に空白を入れることはできません")

    return {"ok": not problems, "length": length, "problems": problems}
