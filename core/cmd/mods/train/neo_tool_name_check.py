# 判断: ツール名は正規表現の全体一致で判定する。末尾改行を許さないため、$ ではなく fullmatch を使う。型違いは TypeError とする。
import re

# ツール名の命名規則（小文字で始まり、小文字・数字・アンダースコアのみ、全体で 1〜32 文字）
_NAME_PATTERN = re.compile(r"[a-z][a-z0-9_]{0,31}")


# {"責務": "ツール名が命名規則に合うかを判定する", "処理": "小文字で始まり小文字・数字・アンダースコアのみ、全体で 1〜32 文字の形式に全体が一致するかを確認する", "引数": {"name": "判定するツール名（str）"}, "戻り値": "ok と problems を持つ辞書。合えば ok が true で problems は空、合わなければ ok が false で problems に理由を 1 件入れる", "エラー": {"TypeError": "name が str でない"}}
def neo_tool_name_check(name: str) -> dict:
    # 型を先に確認する（str 以外は受け付けない）
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 命名規則に全体が一致するかを確認する
    if _NAME_PATTERN.fullmatch(name):
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["ツール名の形式が不正です"]}
