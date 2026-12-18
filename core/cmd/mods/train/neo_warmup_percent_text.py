# 判断: ウォームアップの進捗は整数の切り捨てで百分率にし、step が warmup 以上なら 100% と書く。割合の小数は表示しない。


# {"責務": "ウォームアップの進み具合を日本語の一行にする", "処理": "step と warmup から百分率を整数の切り捨てで求め、「ウォームアップ NN%」の形にする。step が warmup 以上なら 100", "引数": {"step": "現在のステップ番号。0 以上の int", "warmup": "ウォームアップの総ステップ数。1 以上の int"}, "戻り値": "例: ウォームアップ 42% の形式の文字列", "エラー": {"TypeError": "step または warmup が int でない（bool を含む）", "ValueError": "step が負、または warmup が 1 未満"}}
def neo_warmup_percent_text(step: int, warmup: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(step, bool) or not isinstance(step, int):
        raise TypeError("step は int で指定してください")
    if isinstance(warmup, bool) or not isinstance(warmup, int):
        raise TypeError("warmup は int で指定してください")
    # 値の範囲を確認する
    if step < 0:
        raise ValueError("step は 0 以上である必要があります")
    if warmup < 1:
        raise ValueError("warmup は 1 以上である必要があります")
    # warmup 以上は 100% に丸め、それ未満は整数の切り捨てにする
    if step >= warmup:
        percent = 100
    else:
        percent = step * 100 // warmup
    return f"ウォームアップ {percent}%"
