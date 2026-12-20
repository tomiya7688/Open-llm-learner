"""bitnet_quant.quantize_ternary を utility 操作として呼び出すための薄いラッパーを提供するモジュール。

params 辞書から重み列を取り出し、三値量子化の結果をそのまま返す。
"""

from bitnet_quant import quantize_ternary

# この操作の識別名
OP_NAME = "utility_bitnet_quant_op"


# {
#   "責務": { "run": "params の weights を三値量子化し、その結果を返す" },
#   "処理": [
#     "params が dict であることを確認する",
#     "weights キーが存在することを確認する",
#     "params[\"weights\"] を quantize_ternary に渡し、その戻り値をそのまま返す"
#   ],
#   "引数": { "params": "キー weights に量子化する数値リストを持つ dict" },
#   "戻り値": {
#     "values": "-1・0・1 の int を要素に持つリスト（入力と同じ順序）",
#     "scale": "平均絶対値で求めた倍率（float）"
#   },
#   "副作用": { "なし": "params を変更しない。量子化結果は新しい辞書として返す" },
#   "エラー": {
#     "TypeError": "params が dict でない場合",
#     "ValueError": "weights キーが無い場合、または quantize_ternary が不正な入力を検出した場合"
#   },
#   "補足": [
#     "量子化の仕様と検査は bitnet_quant.quantize_ternary に従う"
#   ]
# }
def run(params: dict) -> dict:
    # params が dict であることを先に確かめる
    if not isinstance(params, dict):
        raise TypeError("params は dict である必要があります")

    # 必要なキー weights が無ければ入力不備として扱う
    if "weights" not in params:
        raise ValueError("params に必要なキー weights がありません")

    # 入力を変更せず、量子化の結果をそのまま返す
    return quantize_ternary(params["weights"])
