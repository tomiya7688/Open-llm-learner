"""第四十五陣（W161〜W168）の配信 op を trainer.OPS に並べるモジュールです。

各 op は wire_*.py の run(params) を呼び、検査の誤り（TypeError・ValueError）を
trainer.InputError に変えて返します。学習の状態には触れません。
"""

import trainer
import wire_batch_mem_check
import wire_batch_size_fit_check
import wire_batch_size_check
import wire_ascii_ratio_check
import wire_bpe_merge_count_check
import wire_bench_tasks_check
import wire_alt_text_len_check
import wire_agent_trace_line_check

# 配信 op の一覧です。キーは OP_NAME、値は入力を検査してから run を呼ぶ関数です。
OPS = {}

# 配線の一覧です。各 wire モジュールの OP_NAME と run を並べます。
_WIRES = (
    wire_batch_mem_check,
    wire_batch_size_fit_check,
    wire_batch_size_check,
    wire_ascii_ratio_check,
    wire_bpe_merge_count_check,
    wire_bench_tasks_check,
    wire_alt_text_len_check,
    wire_agent_trace_line_check,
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
