"""チェックポイントの容量順一覧 list_checkpoints_by_size を配信 op として呼べるようにするモジュールです。"""

from checkpoint_list_by_size import list_checkpoints_by_size

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_checkpoint_list_op"

# 必須の引数名の一覧です。
_REQUIRED_KEYS = ("sizes",)


# {"責務": "配信 op の入力 params を検査し、list_checkpoints_by_size の結果を {\"checkpoints\": [...]} で返す", "処理": "params が dict か確かめ、必須キー sizes の有無を見る。sizes を list_checkpoints_by_size に渡し、各 (名前, 容量) の組を {\"name\": 名前, \"size\": 容量} に変えて包む", "引数": "params: dict。sizes（dict。キーはチェックポイント名の str、値は容量の 0 以上の int）は必須", "戻り値": "dict。{\"checkpoints\": [{\"name\": str, \"size\": int}, ...]}。容量の大きい順、同じ大きさは名前の昇順", "エラー": "params が dict でなければ TypeError。必須キーが無ければ ValueError。sizes の型・範囲の誤りは list_checkpoints_by_size の TypeError・ValueError をそのまま伝える", "補足": "例外は握りつぶさず呼び出し元へ伝える。params と sizes は変更しない"}
def run(params: dict) -> dict:
    # 入力が dict であることを確かめる
    if not isinstance(params, dict):
        raise TypeError(f"params は dict である必要があります: {type(params).__name__}")

    # 必須キーの有無を確かめる。不足は値の誤りとして ValueError にする
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError(f"必須の引数がありません: {', '.join(missing)}")

    # 検査は list_checkpoints_by_size に任せ、その例外はそのまま伝える
    ordered = list_checkpoints_by_size(params["sizes"])

    # 組の並びを、配信で扱いやすい名前付きの dict の一覧に変える
    return {"checkpoints": [{"name": name, "size": size} for name, size in ordered]}
