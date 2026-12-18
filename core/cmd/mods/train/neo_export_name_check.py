# 判断: 名前は re.fullmatch で判定する（$ は末尾の改行を許すため使わない）。形式が合わない名前は例外にせず problems に入れて返す。型違いは TypeError とする。
import re


# {"責務": "書き出し名が使える形式かを判定する", "処理": "name が ^[a-z0-9_-]{1,64}$ に全体一致すれば ok、合わなければ problems に理由を入れて返す", "引数": {"name": "書き出し名。str"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の dict", "エラー": {"TypeError": "name が str でない"}}
def neo_export_name_check(name: str) -> dict:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 形式に全体一致するかを確認する
    if re.fullmatch(r"[a-z0-9_-]{1,64}", name):
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["書き出し名は英小文字・数字・_・- のみの 1〜64 文字にしてください"]}
