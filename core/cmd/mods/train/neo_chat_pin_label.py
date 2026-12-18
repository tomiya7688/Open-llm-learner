# 判断: 純粋関数。副作用なし。
# 第十七陣（U9081）の会話ピン留め表示。ピン留めの有無を表示用の文字にする。
# {"責務":{"module":"ピン留めの有無を表示用の文字に変える"}}


# {"責務":"ピン留めの有無を表示用の文字にする","処理":["bool かを確かめる","True なら「ピン留め中」、False なら「通常」を返す"],"引数":"pinned: ピン留めの有無（bool）","戻り値":"表示用の文字（str）","エラー":"bool 以外（int を含む）は TypeError"}
def neo_chat_pin_label(pinned):
    # bool は int の下位型なので、型を厳しく確かめる（True を 1 として扱わない）
    if type(pinned) is not bool:
        raise TypeError("pinned は bool で指定してください")
    if pinned:
        return "ピン留め中"
    return "通常"
