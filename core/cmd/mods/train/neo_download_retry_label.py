# 判断: 0 回は「1 回目で成功」、1 回以上は「再試行 N 回目」とする。負の回数は ValueError、型違い（bool を含む）は TypeError とする。


# {"責務": "再試行の回数を表示用の一行にする", "処理": "retry_count が 0 なら「1 回目で成功」、1 以上なら「再試行 N 回目」を返す", "引数": {"retry_count": "再試行の回数。0 以上の int"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "retry_count が int でない（bool を含む）", "ValueError": "retry_count が負"}}
def neo_download_retry_label(retry_count: int) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(retry_count, bool) or not isinstance(retry_count, int):
        raise TypeError("retry_count は int で指定してください")
    # 値の範囲を確認する
    if retry_count < 0:
        raise ValueError("retry_count は 0 以上である必要があります")
    # 0 回なら 1 回目で成功、それ以外は再試行の回数を示す
    if retry_count == 0:
        return "1 回目で成功"
    return f"再試行 {retry_count} 回目"
