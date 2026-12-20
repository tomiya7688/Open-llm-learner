"""バッチ上限の純粋関数 fit_batch_size を配信 op として呼べるようにするモジュールです。"""

from batch_size_fit import fit_batch_size

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_batch_fit_op"

# 必須の引数名の一覧です。
_REQUIRED_KEYS = ("free_bytes", "bytes_per_sample")


# {"責務": "配信 op の入力 params を検査し、fit_batch_size の結果を {\"batch_size\": N} で返す", "処理": "params が dict か確かめ、必須キーの有無を見る。reserve_bytes が省略されていれば 0 とし、fit_batch_size に渡して結果を包む", "引数": "params: dict。free_bytes（int）・bytes_per_sample（int）は必須、reserve_bytes（int）は省略可", "戻り値": "dict。{\"batch_size\": N}（N は 0 以上の int）", "エラー": "params が dict でなければ TypeError。必須キーが無ければ ValueError。値の型・範囲の誤りは fit_batch_size の TypeError・ValueError をそのまま伝える", "補足": "例外は握りつぶさず呼び出し元へ伝える。params は変更しない"}
def run(params: dict) -> dict:
    # 入力が dict であることを確かめる
    if not isinstance(params, dict):
        raise TypeError(f"params は dict である必要があります: {type(params).__name__}")

    # 必須キーの有無を確かめる。不足は値の誤りとして ValueError にする
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError(f"必須の引数がありません: {', '.join(missing)}")

    # reserve_bytes は省略可。省略時は 0 として扱う
    reserve_bytes = params.get("reserve_bytes", 0)

    # 検査は fit_batch_size に任せ、その例外はそのまま伝える
    batch_size = fit_batch_size(
        params["free_bytes"],
        params["bytes_per_sample"],
        reserve_bytes,
    )
    return {"batch_size": batch_size}
