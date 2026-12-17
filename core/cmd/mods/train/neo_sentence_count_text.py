# 判断: 空文字と空白だけの入力は 0 文とする。連続する句読点（「！？」など）は 1 つの区切りとして数え、文末記号のない末尾の断片は 1 文として数える。str 以外は TypeError。
# 文末記号の集合。全角と半角の両方を区切りとして扱う
SENTENCE_END_MARKS = "。！？!?"


# {"責務": "日本語テキストの文の数を数えて表示用の文字列にする", "処理": "文末記号を区切りとして、内容のある区間を数え「3 文」の形で返す", "引数": {"text": "文を数える文字列"}, "戻り値": "count（件数）と text（表示文字列）を持つ dict", "エラー": {"TypeError": "text が str でない"}}
def count_sentences(text: str) -> dict:
    # 型を先に確認する（str 以外は文字を走査できないため）
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    count = 0
    # 現在の区間に内容のある文字（空白以外）が入ったかを表す
    has_content = False
    for ch in text:
        if ch in SENTENCE_END_MARKS:
            # 内容のある区間が終わった時だけ 1 文と数える。
            # 連続する記号や先頭の記号で生まれる空の区間を数えないため、ここで判定する。
            if has_content:
                count += 1
            has_content = False
        elif not ch.isspace():
            # 空白だけの区間は文とみなさないため、空白以外の時だけ内容ありにする
            has_content = True
    # 文末記号で終わらない末尾の断片も、内容があれば 1 文として数える
    if has_content:
        count += 1
    # 表示は仕様どおり「件数 文」の形にする（件数と単位の間は半角スペース）
    return {"count": count, "text": f"{count} 文"}
