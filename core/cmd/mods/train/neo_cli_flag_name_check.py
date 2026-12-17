# 判断: フラグ名は「--」の後に英小文字・数字・「-」を 1 文字以上続けたものだけを許可する。「--」だけは名前がないため不正とする。re.fullmatch で末尾改行の混入も防ぐ。
import re

_FLAG_PATTERN = re.compile(r"--[a-z0-9-]+")


# {"責務": "CLI のフラグ名の書式を検査する", "処理": "str であることを確認し、「--」で始まり英小文字・数字・「-」だけの名前なら問題なしを、他なら問題一覧を返す", "引数": {"name": "フラグ名。str"}, "戻り値": "{ok, problems} の dict。正しい名前は ok が true で problems は空、不正な名前は ok が false で problems に「フラグ名が不正」を入れる", "エラー": {"TypeError": "name が str でない"}, "補足": "「--」だけの名前は名前部分がないため不正とする"}
def cli_flag_name_check(name: str) -> dict:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 書式全体が一致するかを確認する
    if _FLAG_PATTERN.fullmatch(name):
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["フラグ名が不正"]}
