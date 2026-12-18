# 判断: owner と name は英数と -_. だけを許し、スラッシュ 1 つで区切った形だけを ok とする。問題は文字列のリストで全部返す。
import re


# {"責務": "Hub のリポジトリ ID が owner/name の形かを検査する", "処理": "スラッシュで分割して部分数を確かめ、owner と name のそれぞれが空でなく英数と -_. だけかを確認して問題を集める", "引数": {"repo_id": "検査するリポジトリ ID の str"}, "戻り値": "ok（bool）と problems（問題文の list）を持つ dict。問題がなければ ok は True", "エラー": {"TypeError": "repo_id が str でない"}}
def neo_hub_repo_id_check(repo_id: str) -> dict:
    # 型を先に確認する
    if not isinstance(repo_id, str):
        raise TypeError("repo_id は str で指定してください")
    problems = []
    # スラッシュの数を先に確かめる（owner/name の形は 2 つに分かれる）
    parts = repo_id.split("/")
    if len(parts) != 2:
        problems.append("スラッシュは 1 つだけ必要です")
        return {"ok": False, "problems": problems}
    owner, name = parts
    # owner と name をそれぞれ確認する（英数と - _ . のみ）
    for label, part in (("owner", owner), ("name", name)):
        if part == "":
            problems.append(f"{label} が空です")
        elif re.fullmatch(r"[A-Za-z0-9._-]+", part) is None:
            problems.append(f"{label} に使えない文字があります")
    return {"ok": not problems, "problems": problems}
