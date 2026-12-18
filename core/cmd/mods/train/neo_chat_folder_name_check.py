# 判断: 純粋関数。副作用なし。


# {"責務":"フォルダ名が空でなく、64 文字以下かを確かめる","処理":["str かを確かめる","空なら problems に入れる","64 文字を超えたら problems に入れる","problems が空なら ok とする"],"引数":"name: フォルダ名（str）","戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書","エラー":"str 以外は TypeError"}
def neo_chat_folder_name_check(name):
    if type(name) is not str:
        raise TypeError("name は str で指定してください")
    problems = []
    if len(name) == 0:
        problems.append("フォルダ名が空です")
    elif len(name) > 64:
        problems.append("フォルダ名が 64 文字を超えています")
    return {"ok": not problems, "problems": problems}
