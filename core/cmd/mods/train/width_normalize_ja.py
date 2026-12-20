"""全角と半角の統一を行う純粋関数を提供するモジュール。"""

# 全角英数字・全角記号（U+FF01〜U+FF5E）と半角（U+0021〜U+007E）の差。
# 内部の変換表の作成にだけ使う。
_FULLWIDTH_OFFSET = 0xFEE0

# 全角の空白（U+3000）の code point。
_FULLWIDTH_SPACE = 0x3000

# 半角の空白（U+0020）の code point。
_HALFWIDTH_SPACE = 0x0020

# 全角の英数字・記号から半角への変換表（str.translate 用）。
# 全角空白も半角空白へ写す。カタカナ（全角・半角）はこの表に含めない。
_TRANSLATION_TABLE = {
    code: code - _FULLWIDTH_OFFSET for code in range(0xFF01, 0xFF5F)
}
_TRANSLATION_TABLE[_FULLWIDTH_SPACE] = _HALFWIDTH_SPACE


# {"責務": "全角の英数字・記号と全角空白を半角にし、カタカナは変えない", "処理": "全角英数字・記号（U+FF01〜U+FF5E）を対応する半角に写し、全角空白（U+3000）を半角空白にする。それ以外の文字は変更しない", "引数": "text: str（変換する文字列）", "戻り値": "str（変換後の文字列。入力と同じ内容なら同じ値）", "エラー": "text が str でなければ TypeError", "補足": "NFKC は半角カタカナを全角にするため使わない。純粋関数で副作用はない"}
def normalize_width_ja(text):
    # 型が str でない場合は、変換前に TypeError を出す。
    if not isinstance(text, str):
        raise TypeError("text は str でなければなりません")
    # 変換表に従って1文字ずつ写す。カタカナ等の対象外の文字は変わらない。
    return text.translate(_TRANSLATION_TABLE)
