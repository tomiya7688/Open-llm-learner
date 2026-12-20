"""損失列の要約関数 summarize_loss を配信 op として呼べるようにするモジュールです。"""

from loss_summary import summarize_loss

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_loss_summary_op"

# 必須の引数名の一覧です。
_REQUIRED_KEYS = ("values",)


# {"責務": "配信 op の入力 params を検査し、summarize_loss の結果の dict をそのまま返す", "処理": "params が dict か確かめ、values キーの有無を見る。values を summarize_loss に渡し、その戻り値をそのまま返す", "引数": "params: dict。values（数値の list）は必須", "戻り値": "dict。{\"count\": N, \"min\": 最小値, \"max\": 最大値, \"last\": 末尾の値}。空の列なら count は 0 で他は None", "エラー": "params が dict でなければ TypeError。values が無ければ ValueError。要素の型・nan の誤りは summarize_loss の TypeError・ValueError をそのまま伝える", "補足": "例外は握りつぶさず呼び出し元へ伝える。params と values は変更しない"}
def run(params: dict) -> dict:
    # 入力が dict であることを確かめる
    if not isinstance(params, dict):
        raise TypeError(f"params は dict である必要があります: {type(params).__name__}")

    # 必須キーの有無を確かめる。不足は値の誤りとして ValueError にする
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError(f"必須の引数がありません: {', '.join(missing)}")

    # 検査は summarize_loss に任せ、その例外はそのまま伝える
    return summarize_loss(params["values"])
