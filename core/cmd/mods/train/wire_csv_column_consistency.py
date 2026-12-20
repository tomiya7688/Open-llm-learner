"""CSV の列数一致検査の純粋関数 csv_column_consistency を配信 op として呼べるようにするモジュールです。"""

import csv_column_consistency

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_csv_column_consistency_op"

# 必須の引数名の一覧です。
_REQUIRED_KEYS = ("text",)


# {"責務": "配信 op の入力 params を検査し、csv_column_consistency の結果を {\"result\": ...} で返す", "処理": "params が dict か確かめ、必須キー text の有無を見る。delimiter があれば渡し、csv_column_consistency に渡して結果を包む", "引数": "params: dict。text（str）は必須。delimiter（1 文字の str）は任意", "戻り値": "dict。{\"result\": csv_column_consistency の戻り値（判定・列数・行数・不一致・理由を持つ dict）}", "フィールド": "なし", "副作用": "なし", "エラー": "params が dict でなければ TypeError。text が無ければ ValueError。値の誤りは csv_column_consistency の ValueError をそのまま伝える", "補足": "例外は握りつぶさず呼び出し元へ伝える。params は変更しない"}
def run(params: dict) -> dict:
    # 入力が dict であることを確かめる
    if not isinstance(params, dict):
        raise TypeError(f"params は dict である必要があります: {type(params).__name__}")

    # 必須キーの有無を確かめる。不足は値の誤りとして ValueError にする
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError(f"必須の引数がありません: {', '.join(missing)}")

    # delimiter は指定があったときだけ渡し、既定値は関数側に任せる
    kwargs = {}
    if "delimiter" in params:
        kwargs["delimiter"] = params["delimiter"]

    # 検査は csv_column_consistency に任せ、その例外はそのまま伝える。params は変更しない
    result = csv_column_consistency.csv_column_consistency(params["text"], **kwargs)
    return {"result": result}
