# 判断: 純粋関数。副作用なし。データ契約の版が「数字.数字」の形なら ok、違えば理由を problems に入れる。

import re


# 版の形（半角数字の並び、ピリオド、半角数字の並び）
_VERSION_PATTERN = re.compile(r"[0-9]+\.[0-9]+")


# {"責務":"データ契約の版が「数字.数字」の形かを判定する","処理":"str 型を確認し、「数字.数字」の正規表現に完全一致するかを調べて ok と problems を作る","引数":{"version":"データ契約の版（str、例 1.0）"},"戻り値":"{\"ok\": bool, \"problems\": [str]}","エラー":{"TypeError":"version が str でない（bool を含む）"}}
def neo_data_contract_version_check(version: str) -> dict:
    # 型を先に確認する（bool は除外する）
    if isinstance(version, bool) or not isinstance(version, str):
        raise TypeError("version は str で指定してください")
    # 形に一致しなければ、版が不正として問題を積む
    if _VERSION_PATTERN.fullmatch(version) is None:
        return {"ok": False, "problems": ["契約の版が不正"]}
    return {"ok": True, "problems": []}
