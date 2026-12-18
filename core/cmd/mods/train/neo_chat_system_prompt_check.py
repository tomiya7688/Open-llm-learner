# 判断: 純粋関数。副作用なし。
# システムの指示が長すぎないかを確かめ、超えていれば問題の文言を返す（U9169）。外部への通信・保存は行わない。
# {"責務":"システムの指示が 4000 字以下かを確かめ、超えたら問題を並べる","処理":"指示の型を検査し、4000 字以下なら ok、超えたら「指示が長すぎる」を problems に入れる","引数":"text はシステムの指示（str）","戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書","エラー":"text が str でない時は TypeError"}
def neo_chat_system_prompt_check(text: str) -> dict:
    # 型を先に確認する
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    # 4000 字以下なら ok、超えたら問題を一つ入れる
    if len(text) <= 4000:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["指示が長すぎる"]}
