# 判断: 名前が「..」を含むか「/」で始まる場合は問題とする。str 以外は TypeError とし、範囲外の値は問題として返す（例外にしない）。


# {"責務": "アーカイブ内の名前が安全かを判定する", "処理": "「..」を含むかと「/」で始まるかを確認し、問題があれば problems に日本語の説明を入れる", "引数": {"name": "アーカイブ内の名前（str）"}, "戻り値": "{\"ok\": 問題がなければ True, \"problems\": 問題の説明のリスト}", "エラー": {"TypeError": "name が str でない"}}
def neo_zip_entry_check(name: str) -> dict:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 問題の説明を集める
    problems = []
    if ".." in name:
        problems.append("「..」を含む")
    if name.startswith("/"):
        problems.append("「/」で始まる")
    return {"ok": not problems, "problems": problems}
