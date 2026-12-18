# 判断: 純粋関数。副作用なし。
# 添付画像の種類が対応する形式かを検査する。

# 対応している画像の種類。大文字小文字は区別し、表の文言どおりに扱う
_SUPPORTED_IMAGE_TYPES = ("png", "jpg", "webp", "gif")


# {"責務":"画像の種類が対応形式かを確かめ、ok と問題の一覧を返す","処理":"型を検査し、対応一覧に無い種類は problems に「画像の種類が未対応」を入れる","引数":{"kind":"画像の種類（str、例 png）"},"戻り値":"ok（bool）と problems（str の一覧）を持つ辞書","エラー":{"TypeError":"kind が str 以外"}}
def neo_chat_image_type_check(kind: str) -> dict:
    # 文字列以外は種類として比べられないため、型で弾く
    if not isinstance(kind, str):
        raise TypeError("kind は str で指定してください")
    # 対応一覧に含まれれば問題なし
    problems = []
    if kind not in _SUPPORTED_IMAGE_TYPES:
        problems.append("画像の種類が未対応")
    return {"ok": not problems, "problems": problems}
