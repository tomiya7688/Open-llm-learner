"""利用者入力のモデル名を、ファイル名に使える安全な名前へ変換する純粋関数。"""

import re

# 英小文字・数字・`-`・`_` 以外の連続する文字を 1 個の `-` にするための正規表現。
_UNSAFE_RUN = re.compile(r"[^a-z0-9_-]+")

# 連続する `-` を 1 個にするための正規表現。
_DASH_RUN = re.compile(r"-{2,}")


# {"責務": "利用者入力のモデル名をファイル名に使える安全な名前にする", "処理": "英小文字・数字・_・- 以外の連続を - にし、連続する - を 1 個にし、前後の - を除き、max_length で切る。切った後に末尾へ残った - も除く", "引数": "name: str（モデル名）、max_length: int（1 以上、既定 64）", "戻り値": "str（安全なモデル名）", "エラー": "name が str でなければ TypeError、max_length が int でない（bool を含む）なら TypeError、max_length が 1 未満なら ValueError、変換後に空になれば ValueError", "補足": "英大文字は小文字化せず、許可された文字以外として - に置き換える。純粋関数で副作用はない"}
def make_model_name_slug(name, max_length=64):
    # 型の検査: 文字列でなければ変換できないので TypeError にする。
    if not isinstance(name, str):
        raise TypeError("name は str である必要があります")
    # bool は int の一種だが、長さの指定としては意味がないため除外する。
    if isinstance(max_length, bool) or not isinstance(max_length, int):
        raise TypeError("max_length は int である必要があります")
    # 長さの検査: 1 未満では空の名前しか作れないので ValueError にする。
    if max_length < 1:
        raise ValueError("max_length は 1 以上である必要があります")

    # 許可されない文字の連続を、まず 1 個の - にそろえる。
    slug = _UNSAFE_RUN.sub("-", name)
    # 連続する - を 1 個にまとめる。
    slug = _DASH_RUN.sub("-", slug)
    # 前後の - を取り除く。
    slug = slug.strip("-")
    # 変換後に何も残らなければ、安全な名前を作れないので ValueError にする。
    if not slug:
        raise ValueError("変換後のモデル名が空になりました")

    # 上限の長さで切り、切った位置が - なら末尾の - も取り除く。
    # 先頭は - ではないため、切っても 1 文字以上は残る。
    slug = slug[:max_length].rstrip("-")
    return slug
