# 判断: 純粋関数。副作用なし。
# 第十七陣（U9082）の発言の長さ検査。長さが上限以下かを問題一覧つきで返す。
# {"責務":{"module":"発言の長さが上限以下かを検査する"}}


# {"責務":"発言の長さが上限以下かを検査する","処理":["型と範囲を確かめる","長さが上限以下なら問題なし、超えたら「発言が長すぎる」を入れる"],"引数":{"length":"発言の長さ（int、0 以上、字）","limit":"上限（int、1 以上）"},"戻り値":"{\"ok\": bool, \"problems\": [str]}","エラー":"型が違う（bool を含む）時は TypeError。長さが 0 未満、上限が 1 未満の時は ValueError"}
def neo_chat_message_len_check(length, limit):
    # bool は int の下位型なので、型を厳しく確かめる
    if type(length) is not int or type(limit) is not int:
        raise TypeError("length と limit は int で指定してください")
    if length < 0:
        raise ValueError("発言の長さは 0 以上で指定してください")
    if limit < 1:
        raise ValueError("上限は 1 以上で指定してください")

    # 上限と同じ長さまでは許し、超えた時だけ問題にする
    if length <= limit:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["発言が長すぎる"]}
