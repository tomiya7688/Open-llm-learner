"""データ配分の純粋関数 plan_data_mix を配信 op として呼べるようにするモジュールです。"""

from data_mix_plan import plan_data_mix

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_data_mix_plan_op"

# 必須の引数名の一覧です。
_REQUIRED_KEYS = ("weights", "total")


# {"責務": "配信 op の入力 params を検査し、plan_data_mix の結果を {\"allocation\": {...}} で返す", "処理": "params が dict か確かめ、必須キーの有無を見る。params から weights と total を取り出して plan_data_mix に渡し、結果を包む", "引数": "params: dict。weights（名前から重みへの dict）・total（int）は必須", "戻り値": "dict。{\"allocation\": {名前: 件数}}（件数の合計は total と一致し、キーは昇順）", "副作用": "なし。params は変更しない", "エラー": "params が dict でなければ TypeError。必須キーが無ければ ValueError。値の型・範囲の誤りは plan_data_mix の TypeError・ValueError をそのまま伝える", "補足": "例外は握りつぶさず呼び出し元へ伝える。引数の検査そのものは plan_data_mix に任せる"}
def run(params: dict) -> dict:
    # 入力が dict であることを確かめる
    if not isinstance(params, dict):
        raise TypeError(f"params は dict である必要があります: {type(params).__name__}")

    # 必須キーの有無を確かめる。不足は値の誤りとして ValueError にする
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError(f"必須の引数がありません: {', '.join(missing)}")

    # 検査は plan_data_mix に任せ、その例外はそのまま伝える
    allocation = plan_data_mix(params["weights"], params["total"])
    return {"allocation": allocation}
