"""割り勘の計算 split_bill を、パラメータ辞書から呼び出す薄い配線モジュール。

計算ロジックは calc_tools.py の split_bill に任せ、ここでは入力の形の検査と呼び出しだけを行う。
標準ライブラリと calc_tools のみに依存する。
"""

from calc_tools import split_bill


# 配線された処理の識別名。
OP_NAME = "utility_split_bill_op"

# 必須のキー。欠けていれば ValueError にする。
_REQUIRED_KEYS = ("total", "people", "mode", "unit")


# {"責務":"パラメータ辞書を受け取り、split_bill の結果を shares キーに入れて返す",
#  "処理":["params が dict か確認する","必須キー（total, people, mode, unit）の有無を検査する","split_bill を params の値で呼ぶ","結果を {\"shares\": 結果} で返す"],
#  "引数":{"params":"dict。キー total（合計金額）、people（人数）、mode（端数の扱い）、unit（丸める単位）を含む"},
#  "戻り値":"{\"shares\": split_bill の戻り値} の dict",
#  "副作用":"なし。params を変更しない",
#  "エラー":{"TypeError":"params が dict でない場合","ValueError":"必須キーが無い場合。値の不正は split_bill の ValueError をそのまま伝える"},
#  "補足":["値の検証は split_bill に任せ、ここでは形（dict とキーの有無）だけを確かめる"]}
def run(params: dict) -> dict:
    # 辞書かどうかを先に確かめる。
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください")

    # 必須キーが揃っているかを確かめる。
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError("params に必要なキーがありません: " + ", ".join(missing))

    # params の値をそのまま渡し、結果を shares に入れて返す。params 自体は書き換えない。
    result = split_bill(params["total"], params["people"], params["mode"], params["unit"])
    return {"shares": result}
