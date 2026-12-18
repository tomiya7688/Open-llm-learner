# 判断: 純粋関数。副作用なし。言語の符号を日本語の表示名にする。


# 言語の符号と表示名の対応表
_LANG_LABELS = {"ja": "日本語", "en": "英語", "mixed": "混在"}


# {"責務":"言語の符号を日本語の表示名にする","処理":"str 型を確認し、対応表（ja・en・mixed）から表示名を引く。対応しない符号は ValueError","引数":{"code":"言語の符号（str、ja・en・mixed のいずれか）"},"戻り値":"表示名（str、日本語・英語・混在のいずれか）","エラー":{"TypeError":"code が str でない（bool を含む）","ValueError":"code が ja・en・mixed のいずれでもない"}}
def neo_data_lang_label(code: str) -> str:
    # 型を先に確認する（bool は除外する）
    if isinstance(code, bool) or not isinstance(code, str):
        raise TypeError("code は str で指定してください")
    # 対応表に無い符号は仕様どおり ValueError にする
    if code not in _LANG_LABELS:
        raise ValueError("言語の符号が不正です: ja・en・mixed のいずれかを指定してください")
    return _LANG_LABELS[code]
