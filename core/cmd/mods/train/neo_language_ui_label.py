# 判断: 表示言語は ja と en だけを受け付ける。大文字や前後の空白は別の値として扱い、ValueError にする。型違いは TypeError とする。


# {"責務": "表示言語の値を画面に出す言語名に変換する", "処理": "lang が ja なら「日本語」、en なら「English」を返す", "引数": {"lang": "表示言語。\"ja\" または \"en\""}, "戻り値": "画面に出す言語名（str）", "エラー": {"TypeError": "lang が str でない", "ValueError": "lang が ja・en 以外"}}
def neo_language_ui_label(lang: str) -> str:
    # 型を先に確認する
    if not isinstance(lang, str):
        raise TypeError("lang は str で指定してください")
    # 対応表にある言語だけ名前を返す
    labels = {"ja": "日本語", "en": "English"}
    if lang not in labels:
        raise ValueError("lang は ja または en で指定してください")
    return labels[lang]
