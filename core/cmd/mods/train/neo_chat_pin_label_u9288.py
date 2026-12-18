# 判断: 純粋関数。副作用なし。


# {"責務":"ピン留めの状態を表示用の文字にする","処理":["bool かを確かめる","True なら「ピン留め」、False なら「通常」を返す"],"引数":"pinned: ピン留めの状態（bool）","戻り値":"表示用の文字（str）","エラー":"bool 以外（int を含む）は TypeError"}
def neo_chat_pin_label_u9288(pinned):
    # bool は int の下位型なので、型を厳しく確かめる（True を 1 として扱わない）
    if type(pinned) is not bool:
        raise TypeError("pinned は bool で指定してください")
    if pinned:
        return "ピン留め"
    return "通常"
