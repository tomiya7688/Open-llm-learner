# 判断: 純粋関数。副作用なし。


# {"責務":"会話の履歴の件数が上限の範囲内かを確かめる","処理":["int かを確かめる","負数なら ValueError にする","0 以上 5000 以下なら ok、5000 を超えたら problems に入れる"],"引数":"count: 会話の履歴の件数（int、0 以上）","戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書","エラー":"int 以外（bool を含む）は TypeError、0 未満は ValueError"}
def neo_chat_history_count_check(count):
    # bool は int の下位型なので、型を厳しく確かめる（True を 1 として扱わない）
    if type(count) is not int:
        raise TypeError("count は int で指定してください")
    if count < 0:
        raise ValueError("count は 0 以上で指定してください")
    problems = []
    if count > 5000:
        problems.append("会話の履歴が 5000 件を超えています")
    return {"ok": not problems, "problems": problems}
