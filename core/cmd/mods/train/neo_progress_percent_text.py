# 判断: 純粋関数。副作用なし。


# {"責務":"進みの完了割合を「NN%」の文字列にする","処理":"型と範囲を確かめ、完了数を総数で割って整数に切り捨て、% を付ける","引数":{"done":"完了数（int 0 以上、総数以下）","total":"総数（int 1 以上）"},"戻り値":"整数で切り捨てた割合と % の文字列","エラー":{"TypeError":"done または total が int でない（bool を含む）","ValueError":"total が 1 未満、または done が 0 未満か total を超える"}}
def neo_progress_percent_text(done: int, total: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(done, bool) or not isinstance(done, int):
        raise TypeError("done は int で指定してください")
    if isinstance(total, bool) or not isinstance(total, int):
        raise TypeError("total は int で指定してください")
    # 総数は 1 以上、完了数は 0〜総数の範囲にする
    if total < 1:
        raise ValueError("total は 1 以上である必要があります")
    if done < 0 or done > total:
        raise ValueError("done は 0〜total の範囲である必要があります")
    # 整数の割り算で切り捨てる（途中で 100% と誤解させない）
    percent = done * 100 // total
    return f"{percent}%"
