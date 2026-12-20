"""モデル名の安全化（make_model_name_slug）を配信 op として呼べるようにする配線モジュール。"""

from model_name_slug import make_model_name_slug

# 配信 op の名前。OPS への登録は親が行う。
OP_NAME = "utility_model_slug_op"

# 既定の上限長。純粋関数の既定値と同じにそろえる。
_DEFAULT_MAX_LENGTH = 64


# {"責務": "モデル名の安全化の純粋関数を、配信 op の入力（辞書）から呼べるようにする", "処理": "params から name と max_length を取り出し、make_model_name_slug に渡して結果を {\"slug\": s} に包む。max_length が無ければ 64 を使う", "引数": "params: dict（name: str（必須）、max_length: int（任意、既定 64））", "戻り値": "dict（{\"slug\": str}）", "エラー": "params が dict でなければ TypeError、name が無ければ ValueError。それ以外の不正値は make_model_name_slug が投げる TypeError・ValueError をそのまま伝える", "補足": "副作用はない。入力の検査は純粋関数に任せ、ここでは受け渡しだけを行う"}
def run(params):
    # 入力の型の検査: 辞書でなければ項目を取り出せないので TypeError にする。
    if not isinstance(params, dict):
        raise TypeError("params は dict である必要があります")
    # 必須項目の検査: name が無ければ変換できないので ValueError にする。
    if "name" not in params:
        raise ValueError("name は必須です")
    # max_length は任意。省略時は純粋関数の既定値と同じ 64 を使う。
    max_length = params.get("max_length", _DEFAULT_MAX_LENGTH)
    # 純粋関数の結果を、配信 op の出力の形に包んで返す。
    slug = make_model_name_slug(params["name"], max_length)
    return {"slug": slug}
