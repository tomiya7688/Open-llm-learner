"""第六十三陣（W305〜W312）の配信 op を trainer.OPS に並べるモジュールです。

各 op は wire_*.py の run(params) を呼び、検査の誤り（TypeError・ValueError）を
trainer.InputError に変えて返します。学習の状態には触れません。
"""

import trainer
import wire_disk_free_check
import wire_disk_io_warn_check
import wire_download_resume_check
import wire_eval_sample_count_check
import wire_eval_score_check
import wire_eval_seconds_check
import wire_eval_set_name_check
import wire_eval_split_check

OPS = {}

_WIRES = (
    wire_disk_free_check,
    wire_disk_io_warn_check,
    wire_download_resume_check,
    wire_eval_sample_count_check,
    wire_eval_score_check,
    wire_eval_seconds_check,
    wire_eval_set_name_check,
    wire_eval_split_check,
)


# {"責務": "wire モジュールの run を、入力の誤りを InputError に変える配信 op として包む", "処理": "run(params) の TypeError・ValueError を InputError にして返す", "引数": "module: OP_NAME と run を持つ wire モジュール", "戻り値": "入力を受けて結果を返す関数", "副作用": "なし", "エラー": "入力の誤りは InputError", "補足": "学習の状態には触れない"}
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
