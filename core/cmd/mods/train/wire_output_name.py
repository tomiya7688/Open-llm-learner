"""保存名の検査 check_output_name を配信 op として呼べるようにするモジュールです。"""

from output_name_check import check_output_name

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_output_name_op"

# 必須の引数名です。
_REQUIRED_KEY = "name"


# {"責務": "配信 op の入力 params を検査し、check_output_name の結果を {\"problem\": 結果} で返す", "処理": "params が dict か確かめ、name の有無を見る。name を check_output_name に渡し、その戻り値（問題の文字列または None）を包んで返す", "引数": "params: dict。name（str）は必須", "戻り値": "dict。{\"problem\": 問題の説明文（str）または None}", "エラー": "params が dict でなければ TypeError。name が無ければ ValueError。name の型の誤りは check_output_name の TypeError をそのまま伝える", "副作用": "なし。params は変更しない"}
def run(params: dict) -> dict:
    # 入力が dict であることを確かめる
    if not isinstance(params, dict):
        raise TypeError(f"params は dict である必要があります: {type(params).__name__}")

    # name の有無を確かめる。不足は値の誤りとして ValueError にする
    if _REQUIRED_KEY not in params:
        raise ValueError(f"必須の引数がありません: {_REQUIRED_KEY}")

    # 検査は check_output_name に任せ、その例外はそのまま伝える
    problem = check_output_name(params[_REQUIRED_KEY])
    return {"problem": problem}
