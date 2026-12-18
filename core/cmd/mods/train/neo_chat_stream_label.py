# 判断: 状態の語を表示ラベルへ写す対応表だけを使う。対応表に無い語と文字列以外は拒否する。


# 状態の語から表示ラベルへの対応表（仕様の 4 語だけを含む）
_STREAM_LABELS = {
    "waiting": "待機中",
    "streaming": "生成中",
    "done": "完了",
    "error": "失敗",
}


# {"責務": "チャットの応答状態を日本語の表示ラベルにする", "処理": "state を対応表で「待機中」「生成中」「完了」「失敗」に写して返す", "引数": {"state": "応答の状態。waiting・streaming・done・error のいずれかの str"}, "戻り値": "表示用の日本語ラベル", "エラー": {"TypeError": "state が str でない", "ValueError": "state が対応表に無い語"}}
def neo_chat_stream_label(state: str) -> str:
    # 型を先に確認する
    if not isinstance(state, str):
        raise TypeError("state は str で指定してください")
    # 対応表にある語だけを受け付ける
    if state not in _STREAM_LABELS:
        raise ValueError("state は waiting・streaming・done・error のいずれかである必要があります")
    return _STREAM_LABELS[state]
