"""適応計算量の停止判定 should_halt を、パラメータ辞書から呼び出す薄い配線モジュール。

判定ロジックは adaptive_halt.py に任せ、ここでは入力の形の検査と呼び出しだけを行う。
標準ライブラリと adaptive_halt のみに依存する。
"""

from adaptive_halt import should_halt


# 配線された処理の識別名。
OP_NAME = "utility_adaptive_halt_op"

# 必須のキー。欠けていれば ValueError にする。
_REQUIRED_KEYS = ("deltas", "threshold", "min_steps")


# run
# {
#   "責務": "パラメータ辞書を受け取り、should_halt の判定結果をそのまま返す。",
#   "処理": "params が dict か確認し、必須キーの有無を検査してから should_halt を params の値で呼び、結果を返す。",
#   "引数": {
#     "params": "dict。キー deltas（変化量の列）、threshold（停止閾値）、min_steps（最小反復数）を含む。"
#   },
#   "戻り値": "should_halt の戻り値（halt, steps, last_delta を持つ dict）をそのまま返す。",
#   "副作用": "なし。params を変更しない。",
#   "エラー": "params が dict でなければ TypeError。必須キーが無ければ ValueError。値の不正は should_halt の ValueError をそのまま伝える。",
#   "補足": "値の検証は should_halt に任せ、ここでは形（dict とキーの有無）だけを確かめる。"
# }
def run(params: dict) -> dict:
    # 辞書かどうかを先に確かめる。
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください")

    # 必須キーが揃っているかを確かめる。
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError("params に必要なキーがありません: " + ", ".join(missing))

    # params の値をそのまま渡し、判定結果を返す。params 自体は書き換えない。
    return should_halt(params["deltas"], params["threshold"], params["min_steps"])
