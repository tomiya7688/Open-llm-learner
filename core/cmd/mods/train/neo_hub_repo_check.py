# 判断: 形式は ASCII の英数字と「-」「_」「.」だけに限り、全文一致（fullmatch）で確かめる。末尾の改行は許さない。
import re

_REPO_PATTERN = re.compile(r"[A-Za-z0-9]+/[A-Za-z0-9_.\-]+")


# {"責務": "ハブのリポジトリ名が owner/name の形かを確かめる", "処理": "英数字の所有者名、「/」、英数字と「-」「_」「.」からなる名前の形かを全文一致で確かめる", "引数": {"name": "リポジトリ名の str（例: owner/model-name）"}, "戻り値": "形が正しければ {ok: true, problems: []}、外れていれば {ok: false, problems: [\"リポジトリ名の形式が不正\"]}", "エラー": {"TypeError": "name が str でない（bool を含む）"}}
def neo_hub_repo_check(name: str) -> dict:
    # 型を先に確認する
    if isinstance(name, bool) or not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 末尾の改行を許さないように全文一致で確かめる
    if _REPO_PATTERN.fullmatch(name):
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["リポジトリ名の形式が不正"]}
