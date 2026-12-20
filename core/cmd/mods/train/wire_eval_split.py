"""固定シードの評価分割 split_eval_fixed_seed を配信 op として呼べるようにするモジュールです。"""

from eval_split import split_eval_fixed_seed

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_eval_split_op"

# 必須の引数名の一覧です。
_REQUIRED_KEYS = ("lines", "ratio", "seed")


# {"責務": "配信 op の入力 params を検査し、split_eval_fixed_seed の結果を {\"train\": 学習側, \"eval\": 評価側} で返す", "処理": "params が dict か確かめ、必須キー lines・ratio・seed の有無を見る。そろっていれば split_eval_fixed_seed に渡し、返された 1 つ目を train、2 つ目を eval として包む", "引数": "params: dict。lines（list[str]）・ratio（0 以上 1 未満の数）・seed（int）は必須", "戻り値": "dict。{\"train\": list[str], \"eval\": list[str]}", "エラー": "params が dict でなければ TypeError。必須キーが無ければ ValueError。値の型・範囲の誤りは split_eval_fixed_seed の TypeError・ValueError をそのまま伝える", "補足": "例外は握りつぶさず呼び出し元へ伝える。params と lines は変更しない。同じ入力と seed なら同じ結果になる"}
def run(params: dict) -> dict:
    # 入力が dict であることを確かめる
    if not isinstance(params, dict):
        raise TypeError(f"params は dict である必要があります: {type(params).__name__}")

    # 必須キーの有無を確かめる。不足は値の誤りとして ValueError にする
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError(f"必須の引数がありません: {', '.join(missing)}")

    # 検査は split_eval_fixed_seed に任せ、その例外はそのまま伝える
    train_lines, eval_lines = split_eval_fixed_seed(
        params["lines"],
        params["ratio"],
        params["seed"],
    )
    return {"train": train_lines, "eval": eval_lines}
