# 判断: 純粋関数。副作用なし。


# {"責務":"コードブロックの閉じ忘れを検査する","処理":"「```」の数が偶数なら ok、奇数なら「コードブロックが閉じていない」を problems に入れる","引数":"fence_count は「```」の数（int、0 以上）","戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書","エラー":"int 以外と bool は TypeError、負の数は ValueError"}
def neo_chat_code_fence_check(fence_count: int) -> dict:
    # bool は int の一種だが、個数として扱うと誤りになるため型エラーにする
    if isinstance(fence_count, bool) or not isinstance(fence_count, int):
        raise TypeError("fence_count は bool 以外の int で指定してください")
    if fence_count < 0:
        raise ValueError("fence_count は 0 以上で指定してください")
    # 「```」は開きと閉じで対になるので、奇数なら閉じていない
    if fence_count % 2 == 0:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["コードブロックが閉じていない"]}
