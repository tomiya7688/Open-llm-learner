# 判断: 純粋関数。副作用なし。

# 会話の名前の上限字数（仕様表の 80 字以下）
_NAME_MAX_LEN = 80


# {"責務":"会話の名前が空でなく上限字数以下かを検査する","処理":"型を確かめ、空白だけの名前と 80 字超えを問題として積む","引数":"name: 会話の名前（str）","戻り値":"{\"ok\": bool, \"problems\": [str]}","エラー":"str 以外は TypeError"}
def neo_chat_session_name_check(name: str) -> dict:
    # 名前は文字列で与える仕様なので、それ以外の型は型エラーにする
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    problems = []
    # 空白だけの名前は実質的に空とみなす
    if not name.strip():
        problems.append("名前が不正")
    # 80 字ちょうどは許容するため、超えた場合だけ問題にする
    elif len(name) > _NAME_MAX_LEN:
        problems.append("名前が不正")
    return {"ok": not problems, "problems": problems}
