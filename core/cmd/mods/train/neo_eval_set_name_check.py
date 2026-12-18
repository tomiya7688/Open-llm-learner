# 判断: 名前の判定は fullmatch で行い、末尾改行を一致させない。型違いは TypeError、命名規則に合わない場合は問題一覧を返す。
import re

# 評価セット名の命名規則（英小文字・数字・_・- の 1〜40 文字）
_NAME_PATTERN = re.compile(r"[a-z0-9_-]{1,40}")


# {"責務": "評価セット名が命名規則に合うかを判定する", "処理": "name を ^[a-z0-9_-]{1,40}$ と同じ規則で fullmatch し、合えば ok、合わなければ問題を一覧に入れる", "引数": {"name": "評価セット名。str"}, "戻り値": "ok と problems を持つ辞書。ok は bool、problems は list", "エラー": {"TypeError": "name が str でない"}}
def eval_set_name_check(name: str) -> dict:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 命名規則に合うかを確認する（fullmatch なので末尾の改行は一致しない）
    if _NAME_PATTERN.fullmatch(name):
        return {"ok": True, "problems": []}
    return {
        "ok": False,
        "problems": ["評価セット名は英小文字・数字・_・- の 1〜40 文字で指定してください"],
    }
