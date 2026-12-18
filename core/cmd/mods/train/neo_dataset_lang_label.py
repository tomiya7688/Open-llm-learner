# 判断: 純粋関数。副作用なし。


# {"責務": "データの言語の記号を日本語の表示名にする", "処理": "ja・en・mixed をそれぞれ「日本語」「英語」「混在」に対応させて返す。対応表に無い記号は ValueError", "引数": {"lang": "データの言語。str で ja・en・mixed のいずれか"}, "戻り値": "表示名の文字列（日本語・英語・混在のいずれか）", "エラー": {"TypeError": "lang が str でない", "ValueError": "lang が ja・en・mixed のいずれでもない"}}
def neo_dataset_lang_label(lang: str) -> str:
    # 型を先に確認する
    if not isinstance(lang, str):
        raise TypeError("lang は str で指定してください")
    # 記号と表示名の対応表
    labels = {"ja": "日本語", "en": "英語", "mixed": "混在"}
    # 対応表に無い記号は範囲外として扱う
    if lang not in labels:
        raise ValueError("lang は ja・en・mixed のいずれかです")
    return labels[lang]
