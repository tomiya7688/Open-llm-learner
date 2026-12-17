# 判断: 要素が dict でない、name が無い・str でない・空白だけ、adopted が無い・bool でない場合は例外にせず problems に記録する。registry 自体が list でなければ TypeError にする。
"""手法の登録（list of dict）を検査し、問題の一覧を返すモジュール。外部接続・ファイル書き込み・GUI は行わない。"""


# {"責務": "手法の登録の一覧を検査し、各要素が name と adopted を正しく持つかを確かめる", "処理": "要素ごとに dict か、name が空でない str か、adopted が bool かを確かめ、問題を日本語の説明として集める", "引数": "registry: 手法の登録の list。各要素は name（空でない str）と adopted（bool）を持つ dict であるべき", "戻り値": "問題が無ければ {\"ok\": True, \"problems\": []}、あれば {\"ok\": False, \"problems\": [説明の str の list]}", "エラー": "registry が list でなければ TypeError。要素の不備は例外にせず problems に記録する", "補足": "外部への接続や書き込みは行わない純粋関数"}
def check_registry(registry: list) -> dict:
    # 型の確認：registry 自体は list でなければならない
    if not isinstance(registry, list):
        raise TypeError("registry は list である必要があります")
    problems = []
    for index, item in enumerate(registry):
        label = f"要素{index}"
        # 要素が dict でなければ、以降の確認はできないので記録して次へ進む
        if not isinstance(item, dict):
            problems.append(f"{label}: dict ではありません（{type(item).__name__}）")
            continue
        # name は空でない str である必要がある
        if "name" not in item:
            problems.append(f"{label}: name がありません")
        elif not isinstance(item["name"], str):
            problems.append(f"{label}: name が str ではありません")
        elif item["name"].strip() == "":
            problems.append(f"{label}: name が空です")
        # adopted は bool である必要がある
        if "adopted" not in item:
            problems.append(f"{label}: adopted がありません")
        elif not isinstance(item["adopted"], bool):
            problems.append(f"{label}: adopted が bool ではありません")
    return {"ok": not problems, "problems": problems}
