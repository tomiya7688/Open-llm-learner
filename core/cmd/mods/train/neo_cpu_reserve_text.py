# 判断: 純粋関数。副作用なし。

# {"責務":"残すコア数を表示文字列にする","処理":"値が 0 なら「全コアを使う」、1 以上なら「N コアを空けておく」を返す","引数":"reserve: 残すコア数（int 0 以上）","戻り値":"表示用の str","エラー":"型が違えば TypeError、負の数は ValueError","副作用":"なし"}
def neo_cpu_reserve_text(reserve):
    # bool は int として扱わず TypeError にする
    if isinstance(reserve, bool) or not isinstance(reserve, int):
        raise TypeError("reserve は int である必要があります")
    if reserve < 0:
        raise ValueError("reserve は 0 以上で指定してください")
    if reserve == 0:
        return "全コアを使う"
    return f"{reserve} コアを空けておく"
