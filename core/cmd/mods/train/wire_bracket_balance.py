"""括弧の釣り合い検査の純粋関数 bracket_balance_check を配信 op として呼べるようにするモジュールです。"""

import bracket_balance_check

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_bracket_balance_op"

# 必須の引数名です。
_REQUIRED_KEY = "text"


# {"責務": "配信 op の入力 params を検査し、bracket_balance_check の結果を {\"result\": ...} で返す", "処理": "params が dict か確かめ、必須キー text の有無を見る。text を bracket_balance_check に渡し、結果を包む", "引数": "params: dict。text（str）は必須", "戻り値": "dict。{\"result\": bracket_balance_check の戻り値}", "フィールド": "なし", "副作用": "なし", "エラー": "params が dict でなければ TypeError。text が無ければ ValueError。text の型の誤りは bracket_balance_check の ValueError をそのまま伝える", "補足": "例外は握りつぶさず呼び出し元へ伝える。params は変更しない"}
def run(params: dict) -> dict:
    # 入力が dict でなければ型の誤りとして扱います。
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください")
    # 必須キーが無ければ値の誤りとして扱います。
    if _REQUIRED_KEY not in params:
        raise ValueError("text が指定されていません")
    # params を変更せず、検査結果だけを包んで返します。
    result = bracket_balance_check.bracket_balance_check(params[_REQUIRED_KEY])
    return {"result": result}
