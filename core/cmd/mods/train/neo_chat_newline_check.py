# 判断: 純粋関数。副作用なし。
# 入力の文字列（改行を含む）が 1000 文字以下かを確かめ、超えていれば問題の文言を返す（U9219）。外部への通信・保存は行わない。
# {"責務":"入力の文字列が 1000 文字以下かを確かめる","処理":"入力の型を検査し、1000 文字以下なら ok、超えたら「入力が 1000 文字を超えている」を problems に入れる","引数":"value は入力の文字列（str、改行を含みうる）","戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書","エラー":"value が str でない（None を含む）時は TypeError"}
def neo_chat_newline_check(value: str) -> dict:
    # 型を先に確認する（None も str ではないので拒否する）
    if not isinstance(value, str):
        raise TypeError("value は str で指定してください")
    # 文字数（改行も1文字として数える）が 1000 以下なら ok
    if len(value) <= 1000:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["入力が 1000 文字を超えている"]}
