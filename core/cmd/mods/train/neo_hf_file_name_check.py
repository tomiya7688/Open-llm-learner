# 判断: 判定結果は仕様どおり {"ok", "problems"} で返す。正規表現は fullmatch を使い、末尾の改行を通さない。
import re

_NAME_PATTERN = re.compile(r"[A-Za-z0-9._-]+")


# {"責務": "取得ファイル名が安全な形式かを判定する", "処理": "英数字と . _ - のみで構成されるか、「..」を含まないかを確認し、問題を一覧にする", "引数": {"name": "取得ファイル名（str）"}, "戻り値": "{\"ok\": 問題がなければ True, \"problems\": 問題の説明の list}", "エラー": {"TypeError": "name が str でない"}}
def neo_hf_file_name_check(name: str) -> dict:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 文字種と「..」を確認する
    problems = []
    if _NAME_PATTERN.fullmatch(name) is None:
        problems.append("ファイル名に使えない文字が含まれています")
    if ".." in name:
        problems.append("ファイル名に「..」を含めることはできません")
    return {"ok": not problems, "problems": problems}
