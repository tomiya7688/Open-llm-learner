# 判断: 純粋関数。副作用なし。


# {"責務":"使った文脈の割合を「文脈 N%」の表示文字列にする","処理":"両方の型と範囲を検査し、使用量の上限に対する割合を整数に四捨五入して表示する","引数":{"used":"使った文脈（int、0 以上）","limit":"文脈の上限（int、1 以上）"},"戻り値":"「文脈 N%」形式の str","エラー":{"TypeError":"used または limit が int でない（bool を含む）","ValueError":"used が負、limit が 1 未満、または used が limit を超える"},"副作用":"なし"}
def neo_chat_context_used_text(used: int, limit: int) -> str:
    # 両方の引数を同じ規則で型検査する。bool は int として扱わない
    for name, value in (("used", used), ("limit", limit)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} は int で指定してください")
    # 使用量は 0 以上、上限は 1 以上が仕様
    if used < 0:
        raise ValueError("used は 0 以上である必要があります")
    if limit < 1:
        raise ValueError("limit は 1 以上である必要があります")
    # 使用量が上限を超えるのは仕様外
    if used > limit:
        raise ValueError("used は limit 以下である必要があります")
    # 整数だけで半分切り上げの割合を求める（分子 used*100、分母 limit を四捨五入）
    percent = (used * 200 + limit) // (2 * limit)
    return f"文脈 {percent}%"
