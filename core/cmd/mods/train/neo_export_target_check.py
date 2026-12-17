# 判断: 書き出し先は小文字の完全一致で判定する。未知の値は例外ではなく ok=False で返す。型違い（bool を含む）は TypeError とする。
ALLOWED_TARGETS = ("ollama", "openai", "gguf", "strata")


# {"責務": "書き出し先が対応済みの 4 種類のいずれかかを確認する", "処理": "str 型を確認してから対応済みの一覧と完全一致するかを調べ、一致すれば ok を、他なら未対応の旨の problems を返す", "引数": {"target": "書き出し先の名前（str）。ollama openai gguf strata のいずれか"}, "戻り値": "ok と problems を持つ辞書", "エラー": {"TypeError": "target が str でない（bool を含む）"}}
def export_target_check(target: str) -> dict:
    # 型を先に確認する
    if not isinstance(target, str):
        raise TypeError("target は str で指定してください")
    # 対応済みの一覧と完全一致するかを調べる
    if target in ALLOWED_TARGETS:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["未対応の書き出し先"]}
