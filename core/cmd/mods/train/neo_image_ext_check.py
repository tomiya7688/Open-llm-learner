# 判断: 前後の空白を除き、先頭の「.」は 1 つだけ外す。大文字小文字は区別せず小文字にする。許可外や空文字は ValueError ではなく problems に入れ、ok を False・ext を空文字にする。str 以外は TypeError。
ALLOWED_EXTS = ("png", "jpg", "jpeg", "webp")


# {"責務": "画像の拡張子が許可された形式（png・jpg・jpeg・webp）かを検査する", "処理": "前後の空白と先頭の「.」を除いて小文字にし、許可一覧に含まれるかを判定して結果の dict を組み立てる", "引数": {"ext": "拡張子。先頭の「.」は有っても無くてもよい。大文字小文字は問わない"}, "戻り値": "{\"ok\": bool, \"problems\": [str], \"ext\": str} の dict。ext は正規化した値、不明なら空文字", "エラー": {"TypeError": "ext が str でない"}}
def image_ext_check(ext: str) -> dict:
    # 型を先に確認する（None や数値の拡張子は文字列として扱わない）
    if not isinstance(ext, str):
        raise TypeError("ext は str で指定してください")
    # 前後の空白を除き、先頭の「.」を 1 つだけ外す（「..png」は「.png」となり不正として扱われる）
    normalized = ext.strip()
    if normalized.startswith("."):
        normalized = normalized[1:]
    # 大文字の「PNG」などを受け付けるため、比較の前に小文字にそろえる
    normalized = normalized.lower()
    if normalized in ALLOWED_EXTS:
        return {"ok": True, "problems": [], "ext": normalized}
    # 許可外は問題を 1 件返す。不正な値を ext に残すと後段で誤って使われるため空にする
    return {
        "ok": False,
        "problems": ["拡張子は png・jpg・jpeg・webp のいずれかにしてください"],
        "ext": "",
    }
