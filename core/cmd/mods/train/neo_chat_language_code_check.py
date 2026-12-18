# 判断: 純粋関数。副作用なし。
# 表示の言語として許可する言語コード
_ALLOWED_CODES = ("ja", "en", "zh", "ko", "fr", "de", "es")


# {"責務":"表示の言語コードが許可された一覧に含まれるか検査する","処理":"ja・en・zh・ko・fr・de・es のいずれかなら ok、それ以外は problems に理由を入れる","引数":"code: 表示の言語コード（str）","戻り値":"{\"ok\": bool, \"problems\": [str]}","エラー":"str 以外は TypeError","副作用":"なし"}
def neo_chat_language_code_check(code):
    # 文字列以外は型違いとして拒否する
    if not isinstance(code, str):
        raise TypeError("code は str である必要があります")
    # 許可された一覧に含まれれば問題なし
    if code in _ALLOWED_CODES:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": [f"対応していない言語コードです: {code}"]}
