"""規則表の並び替え sort_rule_rows を配信 op として呼べるようにするモジュールです。"""

from rule_table_sort import sort_rule_rows

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_rule_table_sort_op"

# 必須の引数名の一覧です。
_REQUIRED_KEYS = ("rows", "key")


# {"責務": "配信 op の入力 params を検査し、sort_rule_rows の結果を {\"rows\": [...]} で返す", "処理": "params が dict か確かめ、必須キーの有無を見る。残りの検査は sort_rule_rows に任せ、並び替えた list を包んで返す", "引数": "params: dict。rows（list[dict]）・key（\"rule_kind\" か \"target\"）は必須", "戻り値": "dict。{\"rows\": 並び替えた新しい list}", "エラー": "params が dict でなければ TypeError。必須キーが無ければ ValueError。rows や key の型・値の誤りは sort_rule_rows の TypeError・ValueError をそのまま伝える", "副作用": "なし。params と rows は変更しない", "補足": "例外は握りつぶさず呼び出し元へ伝える。返す list は sort_rule_rows が作る新しい list である"}
def run(params: dict) -> dict:
    # 入力が dict であることを確かめる
    if not isinstance(params, dict):
        raise TypeError(f"params は dict である必要があります: {type(params).__name__}")

    # 必須キーの有無を確かめる。不足は値の誤りとして ValueError にする
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError(f"必須の引数がありません: {', '.join(missing)}")

    # 検査は sort_rule_rows に任せ、その例外はそのまま伝える
    rows = sort_rule_rows(params["rows"], params["key"])
    return {"rows": rows}
