# カリキュラム学習のため、文を短い順に並べた index の列を返す（Issue #142）。文字列の列を受け取り、文字数の昇順に並べた元の index の列を返す。
# 外部への通信・保存・学習の実行は行わない。
# {"責務":{"curriculum_order":"文の列を文字数の昇順に並べ、元の index の列を返す（同じ長さは元の順を保つ）"},
#  "処理":["各要素が文字列か確かめ、文字列でなければ TypeError にする","(文字数, index) の組で安定に並べ替える","index の列だけを返す"],
#  "補足":"Python の sorted は安定ソートなので、キーを文字数だけにしても同じ長さの元の順は保たれる。空の入力は空の列を返す。"}
def curriculum_order(texts):
    # 各要素を先に検査し、非文字列があれば学習を始める前に止める
    lengths = []
    for i, text in enumerate(texts):
        if not isinstance(text, str):
            raise TypeError(
                "texts[%d] は文字列で指定してください（型: %s）" % (i, type(text).__name__)
            )
        lengths.append(len(text))
    # 文字数だけをキーにして安定に並べ、元の index の列を返す
    return sorted(range(len(lengths)), key=lambda i: lengths[i])
