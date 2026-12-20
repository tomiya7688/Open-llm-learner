"""残り時間の純粋関数 estimate_eta を配信 op として呼べるようにするモジュールです。"""

from eta_estimate import estimate_eta

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_eta_op"

# 必須の引数名の一覧です。
_REQUIRED_KEYS = ("done_steps", "total_steps", "elapsed_s")


# {"責務": "配信 op の入力 params を検査し、estimate_eta の結果を {\"eta_seconds\": 秒数} で返す", "処理": "params が dict か確かめ、必須キーの有無を見る。done_steps・total_steps・elapsed_s を estimate_eta に渡し、結果を包む。結果が None の時はそのまま None を入れる", "引数": "params: dict。done_steps（int）・total_steps（int）・elapsed_s（数値）は必須", "戻り値": "dict。{\"eta_seconds\": 残り秒数（float）}。done_steps が 0 の時は {\"eta_seconds\": None}", "エラー": "params が dict でなければ TypeError。必須キーが無ければ ValueError。値の型・範囲の誤りは estimate_eta の TypeError・ValueError をそのまま伝える", "副作用": "なし。params は変更しない", "補足": "例外は握りつぶさず呼び出し元へ伝える"}
def run(params: dict) -> dict:
    # 入力が dict であることを確かめる
    if not isinstance(params, dict):
        raise TypeError(f"params は dict である必要があります: {type(params).__name__}")

    # 必須キーの有無を確かめる。不足は値の誤りとして ValueError にする
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError(f"必須の引数がありません: {', '.join(missing)}")

    # 検査は estimate_eta に任せ、その例外はそのまま伝える
    eta_seconds = estimate_eta(
        params["done_steps"],
        params["total_steps"],
        params["elapsed_s"],
    )

    # 結果が None（完了ステップ 0）の時も、そのまま None を返す
    return {"eta_seconds": eta_seconds}
