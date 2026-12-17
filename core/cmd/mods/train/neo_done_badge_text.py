# 判断: 完了件数の型チェックは bool を除外して TypeError とし、負の件数は ValueError とする。0 件は「完了なし」、1 件以上は「完了 N 件」の形にする。
# 完了件数（int）の型を先に確認する（bool は数値として扱わない）


# {"責務": "完了件数を、バッジ用の日本語文言にする", "処理": "件数が 0 なら「完了なし」を返し、1 以上なら「完了 N 件」の形で返す", "引数": {"done_count": "完了件数。0 以上の int（bool は不可）"}, "戻り値": "バッジ表示用の文字列", "エラー": {"TypeError": "done_count が int でない（bool を含む）", "ValueError": "done_count が負"}}
def done_badge_text(done_count: int) -> str:
    # 型を先に確認する（bool は int の一種だが件数として扱わない）
    if isinstance(done_count, bool) or not isinstance(done_count, int):
        raise TypeError("done_count は int で指定してください")
    # 範囲を確認する
    if done_count < 0:
        raise ValueError("done_count は 0 以上である必要があります")
    # 0 件は「完了なし」にする
    if done_count == 0:
        return "完了なし"
    return f"完了 {done_count} 件"
