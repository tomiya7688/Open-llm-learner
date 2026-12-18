# 判断: 純粋関数。副作用なし。
# {"責務": "画像の画素数（縦×横）が上限以下かを判定し、大きすぎれば問題を返す", "処理": "width・height・limit の型と範囲を確認し、width と height の積が limit 以下なら ok、超えていれば problems に「画像が大きすぎる」を入れる", "引数": {"width": "横の画素数。1 以上の int", "height": "縦の画素数。1 以上の int", "limit": "画素数の上限。1 以上の int"}, "戻り値": "{\"ok\": bool, \"problems\": [...]} の dict", "エラー": {"TypeError": "width・height・limit のいずれかが int でない（bool を含む）", "ValueError": "width・height・limit のいずれかが 1 未満"}}
def image_size_check_u8999(width: int, height: int, limit: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(width, bool) or not isinstance(width, int):
        raise TypeError("width は int で指定してください")
    if isinstance(height, bool) or not isinstance(height, int):
        raise TypeError("height は int で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit は int で指定してください")
    # 範囲を確認する
    if width < 1:
        raise ValueError("width は 1 以上である必要があります")
    if height < 1:
        raise ValueError("height は 1 以上である必要があります")
    if limit < 1:
        raise ValueError("limit は 1 以上である必要があります")
    # 画素数（縦×横）が上限以下なら ok、超えていれば問題を記録する
    if width * height <= limit:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["画像が大きすぎる"]}
