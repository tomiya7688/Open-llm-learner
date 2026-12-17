# 判断: 並び順のキーは 3 種の固定値のみ許可する。大文字小文字は区別し、型違い（bool を含む）は TypeError とする。


# {"責務": "並び順のキーが対応済みの値かを検査する", "処理": "key が name・date・size のいずれかなら ok、他なら「未知の並び順」の problems を返す", "引数": {"key": "並び順のキー。str"}, "戻り値": "{ok: bool, problems: list[str]}", "エラー": {"TypeError": "key が str でない"}, "補足": "対応する値は name date size の 3 つ"}
def neo_sort_key_check(key: str) -> dict:
    # 型を先に確認する
    if not isinstance(key, str):
        raise TypeError("key は str で指定してください")
    # 対応済みの 3 種類なら有効とする
    if key in ("name", "date", "size"):
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["未知の並び順"]}
