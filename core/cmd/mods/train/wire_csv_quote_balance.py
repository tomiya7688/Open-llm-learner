"""CSV の引用符の閉じを検査する純粋関数 csv_quote_balance を配信 op として呼べるようにするモジュールです。"""

from csv_quote_balance import csv_quote_balance

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_csv_quote_balance_op"

# 必須の引数名です。
_REQUIRED_KEY = "text"


# {"責務": "配信 op の入力 params を検査し、csv_quote_balance の結果を {\"result\": ...} で返す", "処理": "params が dict か確かめ、必須キー text の有無を見る。text を csv_quote_balance に渡し、結果を包む", "引数": "params: dict。text（str）は必須", "戻り値": "dict。{\"result\": csv_quote_balance の戻り値（ok と open_line を持つ dict）}", "フィールド": "なし", "副作用": "なし", "エラー": "params が dict でなければ TypeError。text が無ければ ValueError。text の型・空の誤りは csv_quote_balance の TypeError・ValueError をそのまま伝える", "補足": "例外は握りつぶさず呼び出し元へ伝える。params は変更しない"}
def run(params: dict) -> dict:
    # 入力が dict であることを確かめる
    if not isinstance(params, dict):
        raise TypeError(f"params は dict である必要があります: {type(params).__name__}")

    # 必須キーの有無を確かめる。不足は値の誤りとして ValueError にする
    if _REQUIRED_KEY not in params:
        raise ValueError(f"必須の引数がありません: {_REQUIRED_KEY}")

    # 検査は csv_quote_balance に任せ、その例外はそのまま伝える。params は変更しない
    result = csv_quote_balance(params[_REQUIRED_KEY])
    return {"result": result}
