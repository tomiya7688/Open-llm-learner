# 判断: 記憶枠の名前は fullmatch で判定し、末尾の改行を許さない。不適合は例外にせず ok=False と problems で返す。型違いだけは TypeError とする。
import re


# 記憶枠の名前の許容形式（小文字英数字と _ を 1〜32 文字）
SLOT_NAME_PATTERN = re.compile(r"[a-z0-9_]{1,32}")


# {"責務": "記憶枠の名前が規則に合うか確認する", "処理": "name が str であることを確認し、^[a-z0-9_]{1,32}$ に完全一致するか調べる。合わない場合は理由を problems に入れる", "引数": {"name": "記憶枠の名前。str"}, "戻り値": "{\"ok\": 合えば true, \"problems\": 問題の一覧（合えば空）}", "エラー": {"TypeError": "name が str でない"}}
def check_memory_slot(name: str) -> dict:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # fullmatch で末尾の改行を含めて完全一致を確かめる
    if SLOT_NAME_PATTERN.fullmatch(name) is not None:
        return {"ok": True, "problems": []}
    # 合わない理由を日本語で一つ返す
    return {
        "ok": False,
        "problems": ["記憶枠の名前は小文字英数字と _ のみで、1〜32 文字にしてください"],
    }
