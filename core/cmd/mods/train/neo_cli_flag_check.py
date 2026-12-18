# 判断: 引数名は先頭が -- の小文字始まりで、小文字・数字・ハイフンだけを許す。正規表現は標準ライブラリの re のみで判定する。
import re

# 引数名の形式（-- に続けて小文字始まり、小文字・数字・ハイフン）
_NEO_CLI_FLAG_PATTERN_U8543 = re.compile(r"^--[a-z][a-z0-9-]*$")


# {"責務": "CLI の引数名が決まった形式かを判定する", "処理": "引数名が ^--[a-z][a-z0-9-]*$ に合うかを調べ、合えば True を返す", "引数": {"flag": "判定する引数名（str）"}, "戻り値": "合えば True、合わなければ False", "エラー": {"TypeError": "flag が str でない場合"}}
def neo_cli_flag_check(flag: str) -> bool:
    # 型を先に確認する
    if not isinstance(flag, str):
        raise TypeError("flag は str で指定してください")
    # 形式に合うかを判定する（末尾の改行を許さないため fullmatch を使う）
    return _NEO_CLI_FLAG_PATTERN_U8543.fullmatch(flag) is not None
