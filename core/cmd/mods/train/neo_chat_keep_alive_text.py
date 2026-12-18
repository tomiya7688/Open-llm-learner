# 判断: 純粋関数。副作用なし。

# 保持の秒がこの値未満なら「すぐ解放」とする（1 分未満の保持を表す）
_IMMEDIATE_SECONDS = 60


# {"責務":"保持の秒を人が読む文言にする","処理":"型と範囲を確かめ、60秒未満は「すぐ解放」、それ以上は分に切り捨てて「N 分間保持」にする","引数":"sec: 保持の秒（int、0 以上）","戻り値":"文言（str）","エラー":"int 以外や bool は TypeError、負の値は ValueError"}
def neo_chat_keep_alive_text(sec: int) -> str:
    # bool は int の一種だが、保持の秒としては扱わないので型エラーにする
    if isinstance(sec, bool) or not isinstance(sec, int):
        raise TypeError("sec は int で指定してください")
    if sec < 0:
        raise ValueError("sec は 0 以上で指定してください")
    # 1 分未満は保持せず、すぐ解放する
    if sec < _IMMEDIATE_SECONDS:
        return "すぐ解放"
    return f"{sec // 60} 分間保持"
