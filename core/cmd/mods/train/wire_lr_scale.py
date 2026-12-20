"""学習率の調整 op（utility_lr_scale_op）の配信用ラッパー。

設計書: docs/design/user-utilities-19.md の W22 節。
入力の dict を受け取り、純粋関数 scale_lr_by_batch を呼んで結果を返す。
外部状態を持たず、入力の dict を変更しない。
"""

from lr_scale_by_batch import scale_lr_by_batch


# 配信 op の名前。OPS への登録は親が行う
OP_NAME = "utility_lr_scale_op"


# {"責務": "配信 op として学習率の調整を実行し、結果を dict で返す", "処理": "params から base_lr・base_batch・new_batch を取り出し scale_lr_by_batch に渡す。その戻り値を {\"lr\": x} に包んで返す", "引数": "params: dict（base_lr: float、base_batch: int、new_batch: int のキーを持つ）", "戻り値": "dict（{\"lr\": float}）", "エラー": "キーが無い場合は KeyError。値の型・範囲が不正なら scale_lr_by_batch が投げる TypeError・ValueError をそのまま伝える。params が dict でない場合は TypeError", "補足": "入力の dict は変更しない。検査の本体は scale_lr_by_batch 側に任せる"}
def run(params: dict) -> dict:
    # 呼び出し元の入力が dict であることを先に確かめる
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください")

    # 必須キーを取り出す。無ければ KeyError になる
    base_lr = params["base_lr"]
    base_batch = params["base_batch"]
    new_batch = params["new_batch"]

    # 値の検査は純粋関数に任せ、その例外はそのまま伝える
    lr = scale_lr_by_batch(base_lr, base_batch, new_batch)
    return {"lr": lr}
