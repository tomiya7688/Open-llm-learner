# 判断: 純粋関数。副作用なし。
# 翻訳の組（ja-en・en-ja）を表示名に変える（U9066）。通信・保存は行わない。

_PAIR_LABELS = {"ja-en": "日本語→英語", "en-ja": "英語→日本語"}


# {"責務":"翻訳の組（ja-en・en-ja）を表示名（日本語→英語・英語→日本語）に変換する","処理":"引数が文字列か確かめ、対応表から表示名を引く。対応表に無い組は拒否する","引数":"pair: 翻訳の組の文字列（ja-en または en-ja）","戻り値":"表示名の文字列","エラー":"文字列でない時は TypeError。ja-en・en-ja 以外は ValueError","補足":"bool は文字列ではないため TypeError になる"}
def neo_translate_pair_label(pair):
    # 文字列以外（bool を含む）は推測せずに拒否する
    if not isinstance(pair, str):
        raise TypeError("pair は str で指定してください")
    # 対応表に無い組は表示名を作れないので拒否する
    if pair not in _PAIR_LABELS:
        raise ValueError("翻訳の組は ja-en か en-ja で指定してください")
    return _PAIR_LABELS[pair]
