"""チェックポイント容量の純粋関数 estimate_budget を配信 op として呼べるようにするモジュールです。"""

from checkpoint_budget_estimate import estimate_budget

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_checkpoint_budget_op"

# 必須の引数名の一覧です。
_REQUIRED_KEYS = ("max_count", "size_bytes")


# {"責務": "配信 op の入力 params を検査し、estimate_budget の結果を dict で返す", "処理": "params が dict か確かめ、必須キーの有無を見る。足りていれば estimate_budget に渡し、その結果をそのまま返す", "引数": "params: dict。max_count（int）・size_bytes（int）は必須", "戻り値": "dict。{\"total_bytes\": int, \"total_gb\": float}", "フィールド": {"total_bytes": "必要な合計バイト数", "total_gb": "必要な合計 GB（10 の 9 乗バイトを 1 GB とする）"}, "副作用": "ファイル・外部への書き込みなし。params は変更しない", "エラー": "params が dict でなければ TypeError。必須キーが無ければ ValueError。値の型・範囲の誤りは estimate_budget の ValueError をそのまま伝える", "補足": "例外は握りつぶさず呼び出し元へ伝える"}
def run(params: dict) -> dict:
    # 入力が dict であることを確かめる
    if not isinstance(params, dict):
        raise TypeError(f"params は dict である必要があります: {type(params).__name__}")

    # 必須キーの有無を確かめる。不足は値の誤りとして ValueError にする
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError(f"必須の引数がありません: {', '.join(missing)}")

    # 検査は estimate_budget に任せ、その例外はそのまま伝える
    return estimate_budget(params["max_count"], params["size_bytes"])
