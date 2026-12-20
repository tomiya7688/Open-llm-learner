"""公開関数 recommend_preset を配信 op として呼べるようにするモジュールです。"""

from preset_recommend import recommend_preset

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_preset_recommend_op"

# 必須の引数名の一覧です。
_REQUIRED_KEYS = ("tier", "goal")


# {"責務": "配信 op の入力 params を検査し、recommend_preset の結果を {\"preset\": 名前} で返す", "処理": "params が dict か確かめ、必須キー tier と goal の有無を見る。そろっていれば recommend_preset に渡して結果を包む", "引数": "params: dict。tier（str）・goal（str）は必須。他のキーは無視する", "戻り値": "dict。{\"preset\": 名前}（名前は str。分類の時は _classifier 付き）", "エラー": "params が dict でなければ TypeError。必須キーが無ければ ValueError。値の型・区分・目的の誤りは recommend_preset の TypeError・ValueError をそのまま伝える", "補足": "例外は握りつぶさず呼び出し元へ伝える。外部接続・ファイル入出力は行わない。params は変更しない"}
def run(params: dict) -> dict:
    # 入力が dict であることを確かめる
    if not isinstance(params, dict):
        raise TypeError(f"params は dict である必要があります: {type(params).__name__}")

    # 必須キーの有無を確かめる。不足は値の誤りとして ValueError にする
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError(f"必須の引数がありません: {', '.join(missing)}")

    # 検査は recommend_preset に任せ、その例外はそのまま伝える
    preset = recommend_preset(params["tier"], params["goal"])
    return {"preset": preset}
