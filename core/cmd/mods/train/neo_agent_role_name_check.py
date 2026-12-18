# 判断: 役割名は文字列のみ受け付け、正規表現 ^[A-Za-z][A-Za-z0-9_-]{0,31}$ に合えば ok とする。型違いは TypeError とする。
import re


_ROLE_NAME_PATTERN = re.compile(r"^[A-Za-z][A-Za-z0-9_-]{0,31}$")


# {"責務": "役割名が命名規則に合うかを確認する", "処理": "名前の型を確認し、正規表現に合えば ok、合わなければ problems を付けて返す", "引数": {"name": "役割名。str"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "name が str でない"}}
def neo_agent_role_name_check(name: str) -> dict:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 命名規則（英字で始まり、英数字・_・- を合計 32 文字以内）に合うか確認する
    if _ROLE_NAME_PATTERN.match(name):
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["役割名は英字で始まり、英数字・_・- のみ、32 文字以内にしてください"]}
