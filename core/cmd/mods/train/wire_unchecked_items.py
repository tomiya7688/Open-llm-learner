"""持ち物の確認表の未チェック項目を求める処理を、paramsの辞書から呼び出す薄い配線（U4203）。

外部への通信・ファイルの読み書きはしない。paramsは変更しない。
"""

from checklist import unchecked_items

# 操作名。配線の識別子として使う
OP_NAME = "utility_unchecked_items_op"


# {
#   "責務": { "run": "paramsからitemsとcheckedを取り出し、未チェック項目をまとめた辞書を返す" },
#   "処理": [
#     "paramsがdictか確かめる",
#     "itemsとcheckedの両方のキーがあるか確かめる",
#     "unchecked_itemsにparams['items']とparams['checked']を渡す",
#     "結果を {'unchecked': 結果} に包んで返す"
#   ],
#   "引数": {
#     "params": "itemsとcheckedのキーを持つdict。変更しない"
#   },
#   "戻り値": { "result": "{'unchecked': 未チェック項目のlist}" },
#   "副作用": "なし。paramsは読むだけで変更しない",
#   "エラー": {
#     "TypeError": "paramsがdictでない",
#     "ValueError": "itemsまたはcheckedのキーが無い、またはunchecked_itemsが検査で拒否した"
#   },
#   "補足": [
#     "項目の検査はunchecked_items側に任せ、ここでは型とキーの存在だけを確かめる"
#   ]
# }
def run(params: dict) -> dict:
    # 入力の型を確かめる
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください")
    # 必要なキーが両方あるか確かめる
    for key in ("items", "checked"):
        if key not in params:
            raise ValueError(f"params に必要なキーがありません: {key!r}")
    # 未チェック項目を求めて包む
    remaining = unchecked_items(params["items"], params["checked"])
    return {"unchecked": remaining}
