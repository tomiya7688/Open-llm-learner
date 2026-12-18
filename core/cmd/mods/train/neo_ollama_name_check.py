# 判断: 名前の検査は fullmatch で行い、末尾の改行も不合格にする。型違いは TypeError、規則外は例外にせず problems を返す。
import re


_NAME_PATTERN = re.compile(r"[a-z0-9][a-z0-9._-]{0,63}")


# {"責務": "Ollama のモデル名が命名規則に合うかを確認する", "処理": "str 型を確認し、先頭は小文字英数字・続きは小文字英数字と . _ - で合計 64 文字以内かを調べる。合えば ok、合わなければ外れた点を problems に並べる", "引数": {"name": "検査するモデル名（str）"}, "戻り値": "キー ok（bool）と problems（list[str]）を持つ dict。合格時は ok が true で problems は空", "エラー": {"TypeError": "name が str でない"}}
def ollama_name_check(name: str) -> dict:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 規則に完全一致すれば合格にする
    if _NAME_PATTERN.fullmatch(name):
        return {"ok": True, "problems": []}
    # 外れた点を一つずつ説明として集める
    problems = []
    if name == "":
        problems.append("空です")
    if len(name) > 64:
        problems.append("64 文字以下にしてください")
    if name != "" and not re.match(r"[a-z0-9]", name[0]):
        problems.append("先頭は小文字英数字にしてください")
    if re.search(r"[^a-z0-9._-]", name):
        problems.append("使える文字は小文字英数字と . _ - です")
    # どの条件にも当たらなかった場合の保険として、必ず一件以上にする
    if not problems:
        problems.append("命名規則に合いません")
    return {"ok": False, "problems": problems}
