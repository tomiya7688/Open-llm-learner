"""第百陣（ごみの収集日・支払い期限の配信 2 件）の配信 op を trainer.OPS に並べるモジュールです。

wire_garbage_schedule_check と wire_bill_due_check の run(params) を呼び、
検査の誤り（TypeError・ValueError）を trainer.InputError に変えて返します。学習の状態には触れません。
"""

import trainer
import wire_bill_due_check
import wire_garbage_schedule_check

# {"責務": "ごみの収集日と支払い期限の op を trainer.OPS に並べる", "処理": "wire の run を包み、TypeError と ValueError を InputError に変える", "引数": "なし", "戻り値": "なし", "副作用": "OPS に鍵と関数を入れる", "エラー": "なし", "補足": "学習の状態には触れない"}
OPS = {}
_WIRES = (
    wire_garbage_schedule_check,
    wire_bill_due_check,
)


# {"責務": "wire の run を包み、検査の誤りを InputError にする", "処理": "run を呼び、TypeError・ValueError を trainer.InputError に変えて投げ直す", "引数": "module: 対象の wire モジュール", "戻り値": "包んだ op 関数", "副作用": "なし", "エラー": "なし", "補足": "学習の状態には触れない"}
def _wrap(module):
    # 包んだ op。入力 req をそのまま wire に渡す
    def op(req):
        try:
            return module.run(req)
        except (TypeError, ValueError) as error:
            raise trainer.InputError(str(error)) from error
    return op


for _module in _WIRES:
    # 各 wire の OP_NAME を鍵にして包んだ op を登録する
    OPS[_module.OP_NAME] = _wrap(_module)
