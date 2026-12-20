"""エージェントのツール呼出し引数を、ツール定義（schema）に照らして検査する純粋関数を提供するモジュール。

画面・学習本体からは呼び出さず、単体で検査できる判定だけを持つ。
標準ライブラリのみに依存する。
"""

# 型名と Python の型判定の対応。bool は int として扱わない。
_TYPE_NAMES = ("str", "int", "float", "bool", "list")


# _matches_type
# {
#   "責務": "1つの値が、型名で指定された型に合うかを判定する。",
#   "処理": "bool は int として扱わず、float は int も許す。型名が未知なら ValueError とする。",
#   "引数": {
#     "value": "検査する値。",
#     "type_name": "型名（str・int・float・bool・list のいずれか）。"
#   },
#   "戻り値": {
#     "matched": "型が合うなら True、合わないなら False。"
#   },
#   "副作用": "なし。",
#   "エラー": "type_name が未知の型名の場合は ValueError。",
#   "補足": "判定は isinstance を使うため、list の要素の型までは見ない。"
# }
def _matches_type(value, type_name: str) -> bool:
    # 型名の妥当性を先に確認する。
    if type_name not in _TYPE_NAMES:
        raise ValueError(f"未知の型名です: {type_name!r}")

    # bool は int の部分型なので、int・float の判定では先に除外する。
    if type_name == "bool":
        return isinstance(value, bool)
    if type_name == "int":
        return isinstance(value, int) and not isinstance(value, bool)
    if type_name == "float":
        # float には int も許すが、bool は許さない。
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if type_name == "str":
        return isinstance(value, str)
    # 残りは list。
    return isinstance(value, list)


# _check_schema
# {
#   "責務": "schema の形と型名が規定どおりかを確認し、不正なら例外にする。",
#   "処理": "schema が dict か確認する。required・optional はそれぞれ省略可だが、あれば dict である必要がある。各キーの型名が既定の5種類かを確認する。",
#   "引数": {
#     "schema": "ツール定義。{\"required\": {キー: 型名}, \"optional\": {キー: 型名}} の形。"
#   },
#   "戻り値": {
#     "required": "必須キーと型名の dict（省略時は空 dict）。",
#     "optional": "任意キーと型名の dict（省略時は空 dict）。"
#   },
#   "副作用": "なし。",
#   "エラー": "schema・required・optional が dict でない場合、または型名が未知の場合は ValueError。",
#   "補足": "schema 自体の不正は呼出し側の誤りなので、errors ではなく例外で知らせる。"
# }
def _check_schema(schema: dict) -> tuple:
    # 全体の形を確認する。
    if not isinstance(schema, dict):
        raise ValueError("schema は dict で指定してください")

    # 必須と任意のテーブルを取り出す。省略時は空とみなす。
    required = schema.get("required", {})
    optional = schema.get("optional", {})
    if not isinstance(required, dict):
        raise ValueError("schema の required は dict で指定してください")
    if not isinstance(optional, dict):
        raise ValueError("schema の optional は dict で指定してください")

    # 型名が既定の5種類以外なら、定義の誤りとして拒否する。
    for table in (required, optional):
        for type_name in table.values():
            if type_name not in _TYPE_NAMES:
                raise ValueError(f"未知の型名です: {type_name!r}")

    return required, optional


# check_tool_args
# {
#   "責務": "ツール呼出しの引数が、ツール定義に合うかを検査する。",
#   "処理": [
#     "schema の形と型名を確認する（不正なら ValueError）。",
#     "args が dict か確認する（不正なら ValueError）。",
#     "必須キーのうち args に無いものを検出する。",
#     "required にも optional にも無いキーを余計なキーとして検出する。",
#     "args に存在するキーごとに、定義の型と合うかを検出する。",
#     "問題点を日本語の短い文で errors に入れ、1件も無ければ ok を True にする。"
#   ],
#   "引数": {
#     "args": "エージェントのツール呼出し引数の dict。",
#     "schema": "ツール定義。{\"required\": {キー: 型名}, \"optional\": {キー: 型名}} の形。型名は str・int・float・bool・list のいずれか。"
#   },
#   "戻り値": {
#     "ok": "問題が1件も無ければ True、あれば False。",
#     "errors": "問題点を日本語の短い文で並べた list。問題が無ければ空 list。"
#   },
#   "副作用": "なし。args と schema を変更しない。",
#   "エラー": "args または schema が dict でない場合、schema の型名が既定の5種類にない場合は ValueError。それ以外の引数の不正は errors に入れて ok を False にする。",
#   "補足": "errors の順は、必須欠落・余計なキー・型違いの順。余計なキーと型違いは、キーを文字列順に並べて報告する。bool は int として扱わず、float には int も許す。"
# }
def check_tool_args(args: dict, schema: dict) -> dict:
    # 引数の型を先に確認する。
    if not isinstance(args, dict):
        raise ValueError("args は dict で指定してください")

    # schema の形と型名を確認し、必須と任意のテーブルを得る。
    required, optional = _check_schema(schema)

    errors = []

    # 必須キーのうち args に無いものを、定義の順に報告する。
    for key in required:
        if key not in args:
            errors.append(f"必須の引数 '{key}' がありません。")

    # 定義に無いキーを余計なキーとして報告する。文字列順に並べて結果を安定させる。
    extra_keys = sorted((k for k in args if k not in required and k not in optional), key=str)
    for key in extra_keys:
        errors.append(f"定義にない引数 '{key}' があります。")

    # 定義にあるキーについて、値の型が合うかを確認する。
    # 必須と任意を合わせた定義を、同じキーは必須側を優先して引く。
    type_table = {**optional, **required}
    for key in sorted((k for k in args if k in type_table), key=str):
        type_name = type_table[key]
        if not _matches_type(args[key], type_name):
            errors.append(
                f"引数 '{key}' の型が違います。期待: {type_name}、実際: {type(args[key]).__name__}。"
            )

    return {"ok": len(errors) == 0, "errors": errors}
