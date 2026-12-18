# 判断: 純粋関数。副作用なし。
# 言語コードと表示名の対応（許可された 7 言語）
_LABELS = {
    "ja": "日本語",
    "en": "英語",
    "zh": "中国語",
    "ko": "韓国語",
    "fr": "フランス語",
    "de": "ドイツ語",
    "es": "スペイン語",
}


# {"責務":"表示の言語コードを日本語の表示名に変える","処理":"対応表で言語コードを表示名（日本語・英語・中国語など）に変える。対応のない コードは拒否する","引数":"code: 表示の言語コード（str）","戻り値":"表示名（str）","エラー":"str 以外は TypeError、対応のないコードは ValueError","副作用":"なし"}
def neo_chat_language_label(code):
    # 文字列以外は型違いとして拒否する
    if not isinstance(code, str):
        raise TypeError("code は str である必要があります")
    # 対応表にない言語は表示名を作れないので拒否する
    if code not in _LABELS:
        raise ValueError(f"対応していない言語コードです: {code}")
    return _LABELS[code]
