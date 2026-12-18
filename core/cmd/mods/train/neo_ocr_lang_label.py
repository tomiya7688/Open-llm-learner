# 判断: OCR の言語コードは ja・en・mixed の三つだけを受け付ける。大文字小文字は区別する（仕様どおり小文字のみ）。型違いは TypeError、未知の値は ValueError とする。


# {"責務": "OCR の言語コードを日本語の表示名にする", "処理": "ja・en・mixed をそれぞれ「日本語」「英語」「混在」に変換する", "引数": {"lang": "言語コード（str、ja・en・mixed のいずれか）"}, "戻り値": "表示名（str）", "エラー": {"TypeError": "lang が str でない", "ValueError": "lang が ja・en・mixed 以外"}}
def neo_ocr_lang_label(lang: str) -> str:
    # 型を先に確認する
    if not isinstance(lang, str):
        raise TypeError("lang は str で指定してください")
    # 対応表にある言語だけ表示名を返す
    labels = {"ja": "日本語", "en": "英語", "mixed": "混在"}
    if lang not in labels:
        raise ValueError("lang は ja・en・mixed のいずれかで指定してください")
    return labels[lang]
