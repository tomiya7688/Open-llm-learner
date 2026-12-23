# 定義元は token_window_split.py の split_token_windows（設計書 docs/design/user-utilities-18.md の R21）。
# この配線は、パラメータ dict から split_token_windows を呼び、結果を windows として返す。

from token_window_split import split_token_windows

OP_NAME = "utility_token_window_split_op"

# 必要なキーの一覧（欠けていれば ValueError にする）
_REQUIRED_KEYS = ("token_ids", "window", "stride")


# {"責務":{"run":"パラメータ dict を検査し、split_token_windows の結果を windows キーに入れて返す"},
#  "処理":["params が dict か確かめる","必要なキー（token_ids, window, stride）が揃っているか確かめる","split_token_windows を params の値で呼ぶ","結果を {\"windows\": 結果} で返す"],
#  "引数":{"params":"token_ids・window・stride を持つ dict（変更しない）"},
#  "戻り値":{"windows":"split_token_windows の戻り値（窓の list）を入れた dict"},
#  "副作用":"params も入力の token_ids も変更しない",
#  "エラー":"params が dict でなければ TypeError、必要なキーが無ければ ValueError。window・stride の範囲外などは split_token_windows の例外をそのまま伝える",
#  "補足":"OP_NAME は配線の識別名で、呼び出し側がこの名前で操作を選ぶ"}
def run(params: dict) -> dict:
    # 入力の型を先に確かめる
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください")

    # 必要なキーが揃っているか確かめる
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError("必要なキーがありません: " + ", ".join(missing))

    # token_ids の型を確かめる（str などは契約どおり ValueError にする）
    if not isinstance(params["token_ids"], list):
        raise ValueError("token_ids は整数のリストで指定してください")

    # 値をそのまま渡す（split_token_windows は入力を変更しない）
    windows = split_token_windows(params["token_ids"], params["window"], params["stride"])
    return {"windows": windows}
