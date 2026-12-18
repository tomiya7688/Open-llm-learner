# 判断: 名前は fullmatch で判定し、末尾改行を許さないため ^ と $ は付けない。形式が合わないのは例外ではなく problems で返す。str 以外は TypeError とする。
import re


# {"責務": "共有する名前が使える形式かを判定する", "処理": "name が英数字と . _ - の 1〜80 文字に全体一致すれば ok を true にし、合わなければ problems に理由を入れる", "引数": {"name": "共有する名前。str"}, "戻り値": "{\"ok\": bool, \"problems\": [str]} の辞書", "エラー": {"TypeError": "name が str でない"}}
def neo_share_name_check(name: str) -> dict:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 全体一致で形式を確認する（末尾の改行を許さないため fullmatch を使う）
    if re.fullmatch(r"[A-Za-z0-9._-]{1,80}", name) is None:
        return {
            "ok": False,
            "problems": ["共有する名前は英数字と . _ - のみの 1〜80 文字にしてください"],
        }
    return {"ok": True, "problems": []}
