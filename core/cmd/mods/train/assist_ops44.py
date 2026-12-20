"""第五十五陣（W241〜W248）の配信 op を trainer.OPS に並べるモジュールです。

各 op は wire_*.py の run(params) を呼び、検査の誤り（TypeError・ValueError）を
trainer.InputError に変えて返します。学習の状態には触れません。
"""

import trainer
import wire_chat_stream_delay_ms_check
import wire_chat_system_prompt_check
import wire_chat_temperature_check
import wire_chat_top_p_check
import wire_agent_trace_count_check
import wire_char_class_check
import wire_chat_theme_check
import wire_chat_tokens_per_sec_check

# 配信 op の一覧です。キーは OP_NAME、値は入力を検査してから run を呼ぶ関数です。
OPS = {}

# 配線の一覧です。各 wire モジュールの OP_NAME と run を並べます。
_WIRES = (
    wire_chat_stream_delay_ms_check,
    wire_chat_system_prompt_check,
    wire_chat_temperature_check,
    wire_chat_top_p_check,
    wire_agent_trace_count_check,
    wire_char_class_check,
    wire_chat_theme_check,
    wire_chat_tokens_per_sec_check,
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
