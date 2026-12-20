"""storage_strategy の公開関数 choose_storage_strategy を配信 op として呼べるようにするモジュールです。"""

from storage_strategy import choose_storage_strategy

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_storage_plan_op"

# 必須の引数名の一覧です。choose_storage_strategy の引数と同じ名前にします。
_REQUIRED_KEYS = ("size_bytes", "recompute_s", "load_s_per_gb")


# {"責務": "配信 op の入力 params を検査し、choose_storage_strategy の結果を {\"strategy\": 文字列} で返す", "処理": "params が dict か確かめ、必須キーの有無を見る。必須キーの値を choose_storage_strategy に渡し、結果を包む", "引数": "params: dict。size_bytes（int）・recompute_s（数値）・load_s_per_gb（数値）は必須", "戻り値": "dict。{\"strategy\": \"store\" または \"recompute\"}", "エラー": "params が dict でなければ TypeError。必須キーが無ければ ValueError。値の型・範囲の誤りは choose_storage_strategy の TypeError・ValueError をそのまま伝える", "補足": "例外は握りつぶさず呼び出し元へ伝える。params は変更しない"}
def run(params: dict) -> dict:
    # 入力が dict であることを確かめる
    if not isinstance(params, dict):
        raise TypeError(f"params は dict である必要があります: {type(params).__name__}")

    # 必須キーの有無を確かめる。不足は値の誤りとして ValueError にする
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError(f"必須の引数がありません: {', '.join(missing)}")

    # 検査は choose_storage_strategy に任せ、その例外はそのまま伝える
    strategy = choose_storage_strategy(
        params["size_bytes"],
        params["recompute_s"],
        params["load_s_per_gb"],
    )
    return {"strategy": strategy}
