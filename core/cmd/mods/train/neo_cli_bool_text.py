# 判断: フラグ名は英小文字で始まり、英小文字とハイフンだけからなる必要がある（空・大文字・数字・アンダースコアは不正で ValueError）。真偽値は bool のみ受け付け、真なら「--フラグ名」、偽なら空文字を返す。偽のときもフラグ名は検査する。
import re

# フラグ名の形式: 先頭は英小文字、以降は英小文字かハイフンのみ
# fullmatch を使うのは、$ が末尾の改行を許してしまうため
_FLAG_NAME_PATTERN = re.compile(r"[a-z][a-z-]*")


# {"責務": "真偽値のフラグを CLI の引数文字列に変換する", "処理": "フラグ名と真偽値の型を確認し、フラグ名の形式を検査してから、真なら「--フラグ名」、偽なら空文字を返す", "引数": {"flag_name": "フラグ名（str）。英小文字で始まり、英小文字とハイフンのみ", "enabled": "フラグを付けるかどうか（bool）"}, "戻り値": "真なら「--フラグ名」、偽なら空文字", "エラー": {"TypeError": "flag_name が str でない、または enabled が bool でない", "ValueError": "flag_name の形式が不正"}}
def cli_bool_text(flag_name: str, enabled: bool) -> str:
    # 型を先に確認する。bool は int の一種なので、真偽値の検査は bool 型で行う
    _check_flag_name_type(flag_name)
    _check_enabled_type(enabled)
    # 名前の形式を確認する。偽のときは何も出力しないが、名前が不正なら呼び出し側の誤りなので早めに知らせる
    _check_flag_name_format(flag_name)
    # 偽のときは引数を付けない（空文字を返す）
    if not enabled:
        return ""
    # 真のときだけ、ハイフン二つを付けた長いオプション名にする
    return "--" + flag_name


# 内部の検査関数。フラグ名が str かを確認する
def _check_flag_name_type(flag_name: object) -> None:
    # str 以外（None や数値など）は名前として扱えないため拒否する
    if not isinstance(flag_name, str):
        raise TypeError("flag_name は str で指定してください")


# 内部の検査関数。真偽値が bool かを確認する
def _check_enabled_type(enabled: object) -> None:
    # 1 や 0 は数値として真偽に見えるが、仕様では bool だけを受け付けるため拒否する
    if not isinstance(enabled, bool):
        raise TypeError("enabled は bool で指定してください")


# 内部の検査関数。フラグ名の形式を確認する
def _check_flag_name_format(flag_name: str) -> None:
    # 空文字や大文字、数字、アンダースコアは CLI の慣習に合わないため不正とする
    if _FLAG_NAME_PATTERN.fullmatch(flag_name) is None:
        raise ValueError("flag_name は英小文字で始まり、英小文字とハイフンのみで指定してください")
