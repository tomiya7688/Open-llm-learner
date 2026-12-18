# 判断: 純粋関数。副作用なし。
# 使った文脈の長さと上限から、文脈の使用割合を「N% 使用」の文字列にする（U9166）。外部への通信・保存は行わない。
# {"責務":"使った文脈の長さと上限から「N% 使用」の表示文字列を作る","処理":"使用量と上限の型と範囲を検査し、使用量×100を上限で整数除算して切り捨てる","引数":"used は使った文脈の長さ（int 0 以上）、limit は文脈の上限（int 1 以上）","戻り値":"「N% 使用」の文字列（N は整数、切捨て）","エラー":"used または limit が int でない（bool を含む）時は TypeError。used が負、limit が 1 未満、used が limit を超える時は ValueError"}
def neo_chat_context_fill_text(used: int, limit: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(used, bool) or not isinstance(used, int):
        raise TypeError("used は int で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit は int で指定してください")
    # 値の範囲を確認する
    if used < 0:
        raise ValueError("used は 0 以上である必要があります")
    if limit < 1:
        raise ValueError("limit は 1 以上である必要があります")
    if used > limit:
        raise ValueError("used は limit 以下である必要があります")
    # 百分率を整数で切り捨てる（浮動小数の誤差を入れない）
    percent = used * 100 // limit
    return f"{percent}% 使用"
