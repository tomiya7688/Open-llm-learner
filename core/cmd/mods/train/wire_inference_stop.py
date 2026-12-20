"""推論の打ち切り判定 should_stop_inference を配信 op として呼べるようにするモジュールです。"""

from inference_stop import should_stop_inference

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_inference_stop_op"

# 必須の引数名の一覧です。
_REQUIRED_KEYS = ("tokens_used", "budget", "confidence", "threshold")


# {"責務": "配信 op の入力 params を検査し、should_stop_inference の結果を {\"stop\": 結果} で返す", "処理": "params が dict か確かめ、必須キーの有無を見る。必須キーを should_stop_inference に渡し、その戻り値を包む", "引数": "params: dict。tokens_used（int）・budget（int）・confidence（float）・threshold（float）はすべて必須", "戻り値": "dict。{\"stop\": True} または {\"stop\": False}", "副作用": "なし。params は変更しない", "エラー": "params が dict でなければ TypeError。必須キーが無ければ ValueError。値の型・範囲の誤りは should_stop_inference の TypeError・ValueError をそのまま伝える", "補足": "例外は握りつぶさず呼び出し元へ伝える。余分なキーは無視する"}
def run(params: dict) -> dict:
    # 入力が dict であることを確かめる
    if not isinstance(params, dict):
        raise TypeError(f"params は dict である必要があります: {type(params).__name__}")

    # 必須キーの有無を確かめる。不足は値の誤りとして ValueError にする
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError(f"必須の引数がありません: {', '.join(missing)}")

    # 検査は should_stop_inference に任せ、その例外はそのまま伝える
    stop = should_stop_inference(
        params["tokens_used"],
        params["budget"],
        params["confidence"],
        params["threshold"],
    )
    return {"stop": stop}
