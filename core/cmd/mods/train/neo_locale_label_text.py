# 判断: 言語地域は ja-JP と en-US の二つだけを受け付ける。他の値は既定言語に置き換えず ValueError にする。

# 表示名の対応表（言語地域 → 日本語の表示名）
_LOCALE_LABELS = {
    "ja-JP": "日本語",
    "en-US": "英語（米国）",
}

# {"責務": "言語地域を日本語の表示名にする", "処理": "ja-JP と en-US を「日本語」「英語（米国）」に対応させる", "引数": {"locale": "言語地域。ja-JP か en-US の str"}, "戻り値": "日本語の表示名の str", "エラー": {"TypeError": "locale が str でない", "ValueError": "locale が ja-JP・en-US のいずれでもない"}}
def neo_locale_label_text(locale: str) -> str:
    # 型を先に確認する
    if not isinstance(locale, str):
        raise TypeError("locale は str で指定してください")
    # 対応表にない言語地域は受け付けない
    if locale not in _LOCALE_LABELS:
        raise ValueError("locale は ja-JP か en-US にしてください")
    return _LOCALE_LABELS[locale]
