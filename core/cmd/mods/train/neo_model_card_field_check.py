# 判断: 純粋関数。副作用なし。


# {"責務":"モデルカードの項目が空でなく 200 字以下かを検査する","処理":"field が str か確かめ、空（空白のみを含む）または 201 字以上なら problems に「項目が不正」を入れ、それ以外は ok にする","引数":"field: カードの項目（str）","戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書","エラー":"field が str でない時 TypeError"}
def neo_model_card_field_check(field: str) -> dict:
    # 型を先に確認する
    if not isinstance(field, str):
        raise TypeError("field は str で指定してください")
    # 空白だけの項目は空として扱い、200 字を超える項目も不正にする
    if field.strip() == "" or len(field) > 200:
        return {"ok": False, "problems": ["項目が不正"]}
    return {"ok": True, "problems": []}
