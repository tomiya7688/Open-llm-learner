# 判断: 停止理由は既知の4語だけを受け付ける。表にない語は推測せず ValueError にする。
# {"責務": "停止理由の英語の語を日本語の表示語にする", "処理": "end・length・stop・error を「完了」「上限到達」「停止指示」「エラー」に変換する", "引数": {"reason": "停止理由の語（str）。end・length・stop・error のいずれか"}, "戻り値": "日本語の表示語（str）", "エラー": {"TypeError": "reason が str でない場合", "ValueError": "reason が4語のどれでもない場合"}}
_NEO_STOP_REASON_TEXT_U8542 = {
    "end": "完了",
    "length": "上限到達",
    "stop": "停止指示",
    "error": "エラー",
}


def neo_stop_reason_text_u8542(reason: str) -> str:
    # 型を先に確認する
    if not isinstance(reason, str):
        raise TypeError("reason は str で指定してください")
    # 表にない語は ValueError にする
    if reason not in _NEO_STOP_REASON_TEXT_U8542:
        raise ValueError("reason は end・length・stop・error のいずれかにしてください")
    return _NEO_STOP_REASON_TEXT_U8542[reason]
