"""第四十三陣（W145〜W152）の配信 op を trainer.OPS に並べるモジュールです。

各 op は wire_*.py の run(params) を呼び、検査の誤り（TypeError・ValueError）を
trainer.InputError に変えて返します。学習の状態には触れません。
"""

import trainer
import wire_agent_step_name_check
import wire_agent_step_order_check
import wire_agent_resume_check
import wire_agent_retry_count_check
import wire_agent_budget_money_check
import wire_agent_cost_guard_check
import wire_agent_confirm_needed_check
import wire_agent_output_size_check

# 配信 op の一覧です。キーは OP_NAME、値は入力を検査してから run を呼ぶ関数です。
OPS = {}

# 配線の一覧です。各 wire モジュールの OP_NAME と run を並べます。
_WIRES = (
    wire_agent_step_name_check,
    wire_agent_step_order_check,
    wire_agent_resume_check,
    wire_agent_retry_count_check,
    wire_agent_budget_money_check,
    wire_agent_cost_guard_check,
    wire_agent_confirm_needed_check,
    wire_agent_output_size_check,
)


# {"責務": "wire モジュールの run を、入力の誤りを InputError に変える配信 op として包む", "処理": "run(params) の TypeError と ValueError を trainer.InputError に変えて返す", "引数": {"module": "wire モジュール"}, "戻り値": "配信 op の関数", "副作用": "なし", "エラー": "なし（返す op の中で入力の誤りを InputError にする）", "補足": "学習の状態には触れない"}
def _wrap(module):
    # 包んだ op の本体。検査の誤りだけを利用者向けの InputError にする
    def op(req):
        try:
            return module.run(req)
        except (TypeError, ValueError) as error:
            raise trainer.InputError(str(error)) from error
    return op


for _module in _WIRES:
    OPS[_module.OP_NAME] = _wrap(_module)
