# 判断: 純粋関数。副作用なし。
# 言語は仕様どおり ja・en・mixed の 3 件のみ対応し、他は ValueError とする。

# 文字認識の言語から表示名への対応表
_OCR_LANG_LABELS = {"ja": "日本語", "en": "英語", "mixed": "混在"}


# {"責務": "文字認識の言語を表示名にする", "処理": "ja を日本語、en を英語、mixed を混在にして返す。他の値は ValueError", "引数": {"lang": "文字認識の言語。str で ja・en・mixed のいずれか"}, "戻り値": "表示名の str", "エラー": {"TypeError": "lang が str でない（bool を含む）", "ValueError": "ja・en・mixed 以外の値"}}
def neo_ocr_lang_label_u9005(lang: str) -> str:
    # 型を先に確認する（str 以外は受け付けない）
    if not isinstance(lang, str):
        raise TypeError("lang は str で指定してください")
    # 対応表に無い値は範囲外として拒否する
    if lang not in _OCR_LANG_LABELS:
        raise ValueError("lang は ja・en・mixed のいずれかである必要があります")
    return _OCR_LANG_LABELS[lang]
