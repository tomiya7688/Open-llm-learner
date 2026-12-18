# 判断: 純粋関数。副作用なし。
# 入力文が空白だけ（空文字を含む）かを確かめ、そうなら「空の入力」を返す（U9220）。外部への通信・保存は行わない。
# {"責務":"入力文が空白だけでないかを確かめる","処理":"入力の型を検査し、空白だけ（空文字を含む）なら problems に「空の入力」を入れ、そうでなければ ok を返す","引数":"value は入力文（str）","戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書","エラー":"value が str でない時は TypeError"}
def neo_chat_empty_input_check(value: str) -> dict:
    # 型を先に確認する
    if not isinstance(value, str):
        raise TypeError("value は str で指定してください")
    # strip() で空白（空白・タブ・改行）を取り除き、何も残らなければ空の入力とする
    if value.strip() == "":
        return {"ok": False, "problems": ["空の入力"]}
    return {"ok": True, "problems": []}
