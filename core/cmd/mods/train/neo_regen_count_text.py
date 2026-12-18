# 判断: 再生成の回数 0 は初回の応答とし、1 以上は「再生成 N 回目」と表す。bool は整数として扱わず TypeError、負の値は ValueError とする。


# {"責務": "再生成の回数を日本語の一行にする", "処理": "count が 0 なら「初回の応答」を返し、1 以上なら「再生成 N 回目」を返す", "引数": {"count": "再生成の回数。0 以上の int"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "count が int でない（bool を含む）", "ValueError": "count が負"}}
def neo_regen_count_text(count: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 範囲を確認する
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    # 0 は初回の応答、1 以上は再生成の回数を表す
    if count == 0:
        return "初回の応答"
    return f"再生成 {count} 回目"
