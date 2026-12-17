# 判断: 要素の不備（非 str・長さ違反・重複）と件数超過はすべて problems に入れて例外にせず、空文字は長さ違反（1 文字未満）として扱う。tags が list でなければ TypeError にする。
# タグのリスト（最大 10 件、各要素は 1〜20 文字の str、重複なし）を検査する純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。

# タグの最大件数
MAX_TAG_COUNT = 10
# タグの最小文字数
MIN_TAG_LEN = 1
# タグの最大文字数
MAX_TAG_LEN = 20


# {"責務":{"check_tags":"タグのリストを検査し、合否と問題の説明の一覧を返す"},
#  "処理":["tags が list か確かめ、違えば TypeError にする","件数が最大を超えていれば問題に入れる","要素を先頭から順に見て、str でない要素は問題に入れて次へ進む","str の要素は文字数が 1〜20 の範囲か確かめ、外れていれば問題に入れる","既に出た文字列と同じなら重複の問題に入れる（同じ文字列は 1 回だけ報告する）","問題が 1 件も無ければ ok を true にする"],
#  "引数":{"tags":"検査するタグのリスト（要素は何でもよい。str 以外は問題として報告する）"},
#  "戻り値":{"ok":"問題が無い時だけ true の bool","problems":"問題の説明の日本語の str の list（見つけた順）"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"tags が list でない時（tuple や None を含む）"},
#  "補足":["要素の不備は例外にしない。呼び出し側は problems を見て判断する","重複は str の要素同士だけで調べる"]}
def check_tags(tags: list) -> dict:
    # list でなければ検査の対象として不正なので拒否する
    if not isinstance(tags, list):
        raise TypeError("tags は list で指定してください")

    problems = []
    # 件数の超過を問題として記録する
    if len(tags) > MAX_TAG_COUNT:
        problems.append(f"タグは最大 {MAX_TAG_COUNT} 件ですが、{len(tags)} 件あります")

    # 既に見た文字列と、重複として報告済みの文字列
    seen = set()
    reported_duplicates = set()
    for index, tag in enumerate(tags):
        # str でない要素は文字数や重複を調べられないので、ここで問題にして次へ進む
        if not isinstance(tag, str):
            problems.append(f"{index} 番目の要素は str ではありません（{type(tag).__name__}）")
            continue

        # 文字数が範囲外なら問題にする
        if not (MIN_TAG_LEN <= len(tag) <= MAX_TAG_LEN):
            problems.append(
                f"{index} 番目のタグは {MIN_TAG_LEN}〜{MAX_TAG_LEN} 文字である必要があります（{len(tag)} 文字）"
            )

        # 同じ文字列が前にあれば重複として、初回だけ報告する
        if tag in seen and tag not in reported_duplicates:
            problems.append(f"タグ「{tag}」が重複しています")
            reported_duplicates.add(tag)
        seen.add(tag)

    return {"ok": len(problems) == 0, "problems": problems}
