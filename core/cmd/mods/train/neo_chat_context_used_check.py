# 判断: 純粋関数。副作用なし。


# {"責務":"使った文脈が上限以下かを検査する","処理":"両方の型と範囲を検査し、使用量が上限以下なら ok、超えたら problems に理由を入れて返す","引数":{"used":"使った文脈（int、0 以上）","limit":"文脈の上限（int、1 以上）"},"戻り値":"{ok: bool, problems: [str]}","エラー":{"TypeError":"used または limit が int でない（bool を含む）","ValueError":"used が負、または limit が 1 未満"},"副作用":"なし"}
def neo_chat_context_used_check(used: int, limit: int) -> dict:
    # 両方の引数を同じ規則で型検査する。bool は int として扱わない
    for name, value in (("used", used), ("limit", limit)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} は int で指定してください")
    # 使用量は 0 以上、上限は 1 以上が仕様
    if used < 0:
        raise ValueError("used は 0 以上である必要があります")
    if limit < 1:
        raise ValueError("limit は 1 以上である必要があります")
    # 境界値（used と limit が等しい）は ok とする
    if used <= limit:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["使った文脈が上限を超えています"]}
