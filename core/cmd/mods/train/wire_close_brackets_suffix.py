"""close_brackets_suffix の純粋関数を配信 op として呼べるようにするモジュールです。"""

import close_brackets_suffix

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_close_brackets_suffix_op"

# 必須の引数名です。
_REQUIRED_KEY = "text"


# {"責務": "配信 op の入力 params を検査し、close_brackets_suffix の結果を {\"suffix\": ...} で返す", "処理": "params が dict か確かめ、必須キー text の有無を見る。text を close_brackets_suffix に渡し、結果を包む", "引数": "params: dict。text（str）は必須", "戻り値": "dict。{\"suffix\": close_brackets_suffix の戻り値}", "フィールド": "なし", "副作用": "なし", "エラー": "params が dict でなければ TypeError。text が無ければ ValueError。text の型の誤りは close_brackets_suffix の ValueError をそのまま伝える", "補足": "例外は握りつぶさず呼び出し元へ伝える。params は変更しない"}
def run(params: dict) -> dict:
    # 入力が dict でなければ型の誤りとして扱います。
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください")
    # 必須キーが無ければ値の誤りとして扱います。
    if _REQUIRED_KEY not in params:
        raise ValueError("text が指定されていません")
    # params を変更せず、補う閉じ括弧の結果だけを包んで返します。
    result = close_brackets_suffix.close_brackets_suffix(params[_REQUIRED_KEY])
    return {"suffix": result}
