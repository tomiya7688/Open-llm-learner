# 判断: 層名は英小文字で始まり、英小文字・数字・「.」「_」だけを許す。大文字、空白、空文字は不正とする。型違い（bool を含む）は TypeError とする。
import re


_LAYER_NAME = re.compile(r"[a-z][a-z0-9._]*")


# {"責務": "層名が命名規則に合うかを確かめる", "処理": "先頭が英小文字で、続きが英小文字・数字・「.」「_」だけかを正規表現で見る", "引数": {"name": "層名の str"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]}", "エラー": {"TypeError": "name が str でない（bool を含む）"}}
def neo_layer_name_check(name: str) -> dict:
    # 型を先に確認する
    if isinstance(name, bool) or not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 命名規則に合うかを確かめる
    if _LAYER_NAME.fullmatch(name):
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["層名が不正"]}
