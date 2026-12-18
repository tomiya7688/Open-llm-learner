# 判断: 純粋関数。副作用なし。

# 文体の値と表示名の対応表。仕様表の polite と plain だけを扱う
_TONE_LABELS = {
    "polite": "です・ます調",
    "plain": "だ・である調",
}


# {"責務": "文体の値を日本語の文体名に変える", "処理": "型を確かめ、polite と plain を対応表で表示名にする", "引数": {"style": "文体の値（str。polite または plain）"}, "戻り値": "文体名（str）", "エラー": {"TypeError": "str 以外", "ValueError": "polite・plain 以外の文字列"}}
def neo_style_tone_label(style: str) -> str:
    # 文体は文字列で与える仕様なので、それ以外の型は型エラーにする
    if not isinstance(style, str):
        raise TypeError("style は str で指定してください")
    # 対応表にない値は仕様外のため値エラーにする
    if style not in _TONE_LABELS:
        raise ValueError("style は polite か plain にしてください")
    return _TONE_LABELS[style]
