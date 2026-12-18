# 判断: 純粋関数。副作用なし。


# {"責務":"ピン留めの件数が上限以下かを確かめる","処理":["count と limit が int かを確かめる","count が負数、limit が 1 未満なら ValueError にする","count が limit 以下なら ok、超えたら problems に入れる"],"引数":"count: ピン留めの件数（int、0 以上）、limit: 上限（int、1 以上）","戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書","エラー":"int 以外（bool を含む）は TypeError、範囲外は ValueError"}
def neo_chat_pin_count_check(count, limit):
    # bool は int の下位型なので、型を厳しく確かめる（True を 1 として扱わない）
    if type(count) is not int or type(limit) is not int:
        raise TypeError("count と limit は int で指定してください")
    if count < 0:
        raise ValueError("count は 0 以上で指定してください")
    if limit < 1:
        raise ValueError("limit は 1 以上で指定してください")
    problems = []
    if count > limit:
        problems.append("ピン留めの件数が上限を超えています")
    return {"ok": not problems, "problems": problems}
