# 判断: 純粋関数。副作用なし。


# {"責務": "保存時の構造の印と現在の構造の印が一致するかを検査する", "処理": "2 つの印の文字列が完全に一致すれば ok、不一致なら problems に「構造が違うため再開できない」を入れる", "引数": {"saved_signature": "保存時の構造の印（str）", "current_signature": "現在の構造の印（str）"}, "戻り値": "ok（bool）と problems（list[str]）を持つ dict", "エラー": {"TypeError": "どちらかの引数が str でない"}}
def neo_resume_compat_check(saved_signature: str, current_signature: str) -> dict:
    # 型を先に確認する
    if not isinstance(saved_signature, str):
        raise TypeError("saved_signature は str で指定してください")
    if not isinstance(current_signature, str):
        raise TypeError("current_signature は str で指定してください")
    # 印が一致すれば再開できる
    if saved_signature == current_signature:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["構造が違うため再開できない"]}
