# 判断: 環境変数名は英大文字で始まり、英大文字・数字・「_」だけを許可する。re.fullmatch で末尾改行の混入も防ぐ。
import re

_ENV_PATTERN = re.compile(r"[A-Z][A-Z0-9_]*")


# {"責務": "環境変数名の書式を検査する", "処理": "str であることを確認し、英大文字で始まり英大文字・数字・「_」だけの名前なら問題なしを、他なら問題一覧を返す", "引数": {"name": "環境変数名。str"}, "戻り値": "{ok, problems} の dict。正しい名前は ok が true で problems は空、不正な名前は ok が false で problems に「環境変数名が不正」を入れる", "エラー": {"TypeError": "name が str でない"}, "補足": "空文字は先頭の英大文字がないため不正になる"}
def env_var_name_check(name: str) -> dict:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 書式全体が一致するかを確認する
    if _ENV_PATTERN.fullmatch(name):
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["環境変数名が不正"]}
