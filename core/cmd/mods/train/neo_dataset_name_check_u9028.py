# 判断: 純粋関数。副作用なし。
import re

# 英小文字・数字・ハイフン・アンダースコアだけの並び
_NAME_PATTERN = re.compile(r"[a-z0-9_-]+")

# {"責務": "データの名前の形式を確かめる", "処理": "英小文字・数字・ハイフン・アンダースコアだけで 1〜64 字なら ok、違えば problems に「データ名の形式が違う」を入れる", "引数": {"name": "データの名前（str）"}, "戻り値": "{\"ok\": bool, \"problems\": [str]} の辞書", "エラー": {"TypeError": "name が str でない"}}
def neo_dataset_name_check_u9028(name: str) -> dict:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 1〜64 字で、許される文字だけで全体が構成されているかを確かめる
    if 1 <= len(name) <= 64 and _NAME_PATTERN.fullmatch(name):
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["データ名の形式が違う"]}
