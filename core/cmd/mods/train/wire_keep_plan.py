"""保持方針の説明文を作る explain_keep_plan を配信 op として呼べるようにするモジュールです。"""

from keep_plan_explain import explain_keep_plan

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_keep_plan_op"

# 必須の引数名の一覧です。
_REQUIRED_KEYS = ("plan",)


# {"責務": "配信 op の入力 params を検査し、explain_keep_plan の結果を {\"text\": 文字列} で返す", "処理": "params が dict か確かめ、必須キー plan の有無を見る。plan を explain_keep_plan に渡して説明文を包む", "引数": "params: dict。plan（dict。keep と delete の二つの list を持つ）は必須", "戻り値": "dict。{\"text\": 残す件数と消す件数を含む日本語の一段落}", "副作用": "なし。params と plan は変更しない", "エラー": "params が dict でなければ TypeError。plan が無ければ ValueError。plan の型・構造の誤りは explain_keep_plan の TypeError・ValueError をそのまま伝える", "補足": "例外は握りつぶさず呼び出し元へ伝える"}
def run(params: dict) -> dict:
    # 入力が dict であることを確かめる
    if not isinstance(params, dict):
        raise TypeError(f"params は dict である必要があります: {type(params).__name__}")

    # 必須キーの有無を確かめる。不足は値の誤りとして ValueError にする
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError(f"必須の引数がありません: {', '.join(missing)}")

    # 検査は explain_keep_plan に任せ、その例外はそのまま伝える
    text = explain_keep_plan(params["plan"])
    return {"text": text}
