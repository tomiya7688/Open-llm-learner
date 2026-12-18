# 判断: 純粋関数。副作用なし。
# {"責務": "画像の形式が許可の集まりに入っているかを判定する", "処理": "fmt が png・jpg・webp のいずれかであることと allowed の型を確認し、fmt が allowed に入っていれば ok、入っていなければ problems に「画像の形式が未対応」を入れる", "引数": {"fmt": "画像の形式。\"png\"・\"jpg\"・\"webp\" のいずれかの str", "allowed": "許可する形式の集まり。list・tuple・set・frozenset のいずれかで、要素は str"}, "戻り値": "{\"ok\": bool, \"problems\": [...]} の dict", "エラー": {"TypeError": "fmt が str でない、または allowed が集まりでない・要素が str でない", "ValueError": "fmt が png・jpg・webp のいずれでもない"}}
def image_format_check(fmt: str, allowed) -> dict:
    # 型を先に確認する
    if not isinstance(fmt, str):
        raise TypeError("fmt は str で指定してください")
    if not isinstance(allowed, (list, tuple, set, frozenset)):
        raise TypeError("allowed は list・tuple・set・frozenset のいずれかで指定してください")
    # 要素の型を確認する
    for item in allowed:
        if not isinstance(item, str):
            raise TypeError("allowed の要素は str で指定してください")
    # 形式の値を確認する（仕様の対象は png・jpg・webp）
    if fmt not in ("png", "jpg", "webp"):
        raise ValueError("fmt は png・jpg・webp のいずれかである必要があります")
    # 許可の集まりに入っていれば ok、入っていなければ問題を記録する
    if fmt in allowed:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["画像の形式が未対応"]}
