"""勾配の積み上げ回数を求める配信 op（utility_grad_accum_op）の入口を提供するモジュール（W21）。

配信の登録は親が行う。この関数は外部へ通信せず、標準ライブラリのみに依存する。
"""

from grad_accum_plan import plan_grad_accum

# 配信の操作名。OPS への登録に使う（登録は親が行う）。
OP_NAME = "utility_grad_accum_op"

# 入力の辞書に必ず含まれるべき鍵の一覧。
_REQUIRED_KEYS = ("micro_batch", "target_batch")


# {"責務": "配信 op の入口として、micro_batch と target_batch から積み上げ回数と実効バッチを返す。", "処理": "params の型と必須鍵を確かめ、plan_grad_accum を呼んで結果を辞書にまとめる。", "引数": {"params": "micro_batch と target_batch を鍵に持つ dict。値は 1 以上の int。"}, "戻り値": "{\"accum\": 積み上げ回数（int）, \"effective\": 実効バッチ（int）} の dict。", "エラー": "params が dict でない時は TypeError。必須の鍵が無い時は ValueError。値の型と範囲の誤りは plan_grad_accum の TypeError・ValueError をそのまま伝える。", "補足": "副作用は無い。params は変更しない。"}
def run(params: dict) -> dict:
    # 入力の形を先に確かめる。dict 以外は鍵を引けないので TypeError にする。
    if not isinstance(params, dict):
        raise TypeError("params は dict である必要があります。")

    # 必須の鍵が欠けていれば、値の誤りとして ValueError にする。
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError(f"必須の項目がありません: {', '.join(missing)}")

    # 値の型と範囲の検査は plan_grad_accum に任せ、その誤りをそのまま伝える。
    accum, effective = plan_grad_accum(params["micro_batch"], params["target_batch"])
    return {"accum": accum, "effective": effective}
