# 補足説明（注記）を入れる位置を決める純粋な関数。
# 文字列の検索だけを行い、画面描画や学習本体には関わらない。標準ライブラリだけを使う。


# {"責務":{"_check_inputs":"引数の型と、語が空文字列でないかを検査する"},
#  "処理":["text が str かを確かめる","terms が list かを確かめる","terms の各要素が str で空文字列でないかを確かめる"],
#  "引数":{"text":"検査する本文","terms":"検査する語の一覧"},
#  "戻り値":"なし（問題があれば例外）",
#  "エラー":{"ValueError":"text が str でない・terms が list でない・要素が str でない・空文字列の場合"}}
def _check_inputs(text, terms):
    # 本文は文字列でなければ検索できない
    if not isinstance(text, str):
        raise ValueError("text は str で指定してください")
    # 語の一覧は list で受け取る（tuple などは拒否する）
    if not isinstance(terms, list):
        raise ValueError("terms は list で指定してください")
    for term in terms:
        if not isinstance(term, str):
            raise ValueError("terms の要素は str で指定してください")
        # 空文字列は最初の位置が常に 0 になり、注記の位置として意味がないので拒否する
        if term == "":
            raise ValueError("terms に空文字列は指定できません")


# {"責務":{"pick_annotation_positions":"語ごとの最初の出現位置から、補足説明の挿入位置を決める"},
#  "処理":["引数を検査する","語ごとに text 中で最初に現れる位置を探す（大文字小文字を区別する）","見つからない語は除く","語の終わりの直後の位置を挿入位置とする","同じ挿入位置は 1 件にまとめ、より前から始まる語を採用する（同じ開始なら先に指定された語）","挿入位置の昇順に並べて返す"],
#  "引数":{"text":"注記を入れる対象の本文","terms":"注記の対象となる語の一覧"},
#  "戻り値":"[{\"term\": 採用した語, \"position\": 語の終わりの直後の 0 始まりの位置}] の list。position の昇順",
#  "エラー":{"ValueError":"text が str でない・terms が list でない・terms の要素が str でない・terms の要素が空文字列の場合"}}
def pick_annotation_positions(text, terms):
    _check_inputs(text, terms)
    # 挿入位置をキーに、採用した語と語の開始位置を覚える（同じ位置は 1 件にまとめる）
    chosen = {}
    for term in terms:
        # 大文字小文字を区別して、最初に現れる位置を探す
        start = text.find(term)
        # 本文に無い語は注記の対象にしない
        if start == -1:
            continue
        # 語の終わりの直後が注記の挿入位置
        end = start + len(term)
        # 同じ挿入位置では、より前から始まる語（より長く届く語）を残す。同じ開始なら先に指定された語を残す
        if end not in chosen or start < chosen[end][1]:
            chosen[end] = (term, start)
    # 挿入位置の昇順に並べ、語と位置の組にして返す
    return [
        {"term": term, "position": end}
        for end, (term, _start) in sorted(chosen.items())
    ]
