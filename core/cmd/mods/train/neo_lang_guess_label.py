# 判断: 言語コードは大文字小文字を区別せず比較する。対応表（ja・en・code）以外は仕様どおり ValueError とする。非文字列は TypeError とする。
# 対応表: 言語コードと表示ラベルの組。
LANG_LABELS = {"ja": "日本語", "en": "英語", "code": "コード"}


# {"責務": "言語コードを日本語の表示ラベルにする", "処理": "lang が ja・en・code のいずれかなら対応する「日本語」「英語」「コード」を返す。それ以外は ValueError にする", "引数": {"lang": "言語コード。ja・en・code のいずれか"}, "戻り値": "表示ラベルの文字列", "エラー": {"TypeError": "lang が文字列でない", "ValueError": "lang が対応表にない言語コード"}}
def neo_lang_guess_label(lang: str) -> str:
    # 型を先に確認する
    if not isinstance(lang, str):
        raise TypeError("lang は文字列で指定してください")
    # 対応表に無いコードは受け付けない
    if lang not in LANG_LABELS:
        raise ValueError("lang は ja・en・code のいずれかである必要があります")
    return LANG_LABELS[lang]
