"""生成文の長さ（文字数）の分布を区間ごとの件数で数えるモジュール。

画面・学習本体からは呼び出さず、単体で検査できる集計だけを持つ。
標準ライブラリのみに依存する。
"""


# length_histogram
# {
#   "責務": "生成文の列を文字数で区間に分け、各区間の件数を数える。",
#   "処理": "各文の len を bin_size で割った商に bin_size を掛けた値（区間の下限）をキーにして件数を加算し、キーを昇順に並べた dict を返す。texts が空なら空の dict を返す。",
#   "引数": {
#     "texts": "生成文の列（各要素は str）。",
#     "bin_size": "区間の幅（1 以上の int）。"
#   },
#   "戻り値": {
#     "histogram": "キーは区間の下限（int）、値は件数（int）。キーは昇順に並ぶ。"
#   },
#   "副作用": "なし。引数を変更しない。",
#   "エラー": "texts が list でない場合は TypeError。bin_size が int でない・1 未満、または texts に str 以外の要素が含まれる場合は ValueError。",
#   "補足": "文字数は len（コードポイント数）で数える。bool は int の部分型だが bin_size では不正として扱う。"
# }
def length_histogram(texts: list[str], bin_size: int) -> dict:
    # 引数の型は計算の前に確認し、不正な値は集計に入れない。
    if not isinstance(texts, list):
        raise TypeError("texts は list で指定してください")
    if isinstance(bin_size, bool) or not isinstance(bin_size, int):
        raise ValueError("bin_size は int で指定してください")
    if bin_size < 1:
        raise ValueError("bin_size は 1 以上で指定してください")

    # 全要素が文字列であることを確認してから数える。
    for text in texts:
        if not isinstance(text, str):
            raise ValueError("texts の要素は str で指定してください")

    # 区間の下限ごとに件数を数える。
    counts: dict[int, int] = {}
    for text in texts:
        lower = (len(text) // bin_size) * bin_size
        counts[lower] = counts.get(lower, 0) + 1

    # キーを昇順に並べ直して返す。
    return {key: counts[key] for key in sorted(counts)}
