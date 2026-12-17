# 判断: 名前は ASCII の英数字と「-」「_」「.」だけに限る（全角や空白は不正）。正規表現は re.fullmatch で全体を照合する。str 以外は TypeError とする。
import re

# 許可する名前の形式（1 文字以上 64 文字以下の ASCII 英数字と - _ .）
_NAME_PATTERN = re.compile(r"[A-Za-z0-9._-]{1,64}")


# {"責務": "データセット名が使える形式かを検査する", "処理": "1 文字以上 64 文字以下で、英数字と「-」「_」「.」だけなら合格にする", "引数": {"name": "データセット名（str）"}, "戻り値": "{\"ok\": bool, \"problems\": list} の辞書", "エラー": {"TypeError": "name が str でない"}}
def neo_dataset_name_check(name: str) -> dict:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 形式に合うかを全体一致で確認する
    if _NAME_PATTERN.fullmatch(name):
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["名前が不正"]}
