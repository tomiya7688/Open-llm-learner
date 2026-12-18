# 判断: 正規表現は re.fullmatch で判定する。re.match の ^...$ は末尾の改行を許すため使わない。不一致時の問題文は一語に固定する。
import re


# {"責務": "設定名が命名規則に合うかを確認する", "処理": "^[a-z][a-z0-9_]{0,47}$ に全体が一致すれば ok、不一致なら problems に問題文を入れて返す", "引数": {"name": "設定名。str"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]}", "エラー": {"TypeError": "name が str でない"}}
def neo_setting_name_check(name: str) -> dict:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 命名規則は先頭が英小文字、続きは英小文字・数字・アンダースコアで最大 48 文字
    if re.fullmatch(r"[a-z][a-z0-9_]{0,47}", name):
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["設定名の形式が不正です"]}
