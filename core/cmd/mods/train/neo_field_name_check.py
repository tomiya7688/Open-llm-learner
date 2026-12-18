# 判断: 項目名の判定は bool で返す（仕様表に problems の文言が無いため）。re.fullmatch を使い、末尾の改行を許さない。型違いは TypeError とする。
import re


# 項目名の形式（先頭は英字または _、続けて英数字と _ を最大 31 文字）
_FIELD_NAME_PATTERN = re.compile(r"[A-Za-z_][A-Za-z0-9_]{0,31}")


# {"責務": "データの項目名が使える形式かを確認する", "処理": "項目名を正規表現で全体一致させ、合えば True を返す", "引数": {"name": "データの項目名。str"}, "戻り値": "形式に合えば True、合わなければ False", "エラー": {"TypeError": "name が str でない"}}
def neo_field_name_check(name: str) -> bool:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 全体一致で判定する（末尾の改行を許さないため re.match ではなく fullmatch を使う）
    return _FIELD_NAME_PATTERN.fullmatch(name) is not None
