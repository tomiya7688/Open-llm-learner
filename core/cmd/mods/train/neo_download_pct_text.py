# 判断: 百分率は整数切捨てで求め、100 を超えたら 100 に丸める。bool は整数として扱わない。
# {"責務": "ダウンロードの進み具合を「NN%」の文字列にする", "処理": "取得済みバイトを総バイトで割って整数切捨ての百分率にし、100 を上限として「NN%」で返す", "引数": {"done_bytes": "取得済みバイト（int 0 以上）", "total_bytes": "総バイト（int 1 以上）"}, "戻り値": "「NN%」形式の文字列", "エラー": {"TypeError": "どちらかが int でない（bool を含む）", "ValueError": "done_bytes が負、または total_bytes が 1 未満"}}
def neo_download_pct_text(done_bytes: int, total_bytes: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(done_bytes, bool) or not isinstance(done_bytes, int):
        raise TypeError("done_bytes は int で指定してください")
    if isinstance(total_bytes, bool) or not isinstance(total_bytes, int):
        raise TypeError("total_bytes は int で指定してください")
    # 値の範囲を確認する
    if done_bytes < 0:
        raise ValueError("done_bytes は 0 以上である必要があります")
    if total_bytes < 1:
        raise ValueError("total_bytes は 1 以上である必要があります")
    # 整数切捨ての百分率にし、100 を上限とする
    pct = min(100, done_bytes * 100 // total_bytes)
    return f"{pct}%"
