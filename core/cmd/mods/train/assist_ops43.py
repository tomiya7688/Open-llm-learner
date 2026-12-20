"""第五十四陣（W233〜W240）の配信 op を trainer.OPS に並べるモジュールです。

各 op は wire_*.py の run(params) を呼び、検査の誤り（TypeError・ValueError）を
trainer.InputError に変えて返します。学習の状態には触れません。
"""

import trainer
import wire_chat_search_query_check
import wire_chat_search_scope_check
import wire_chat_session_limit_check
import wire_chat_session_name_check
import wire_chat_share_expiry_check
import wire_chat_share_guard_check
import wire_chat_speed_tps_check
import wire_chat_stop_state_check

# 配信 op の一覧です。キーは OP_NAME、値は入力を検査してから run を呼ぶ関数です。
OPS = {}

# 配線の一覧です。各 wire モジュールの OP_NAME と run を並べます。
_WIRES = (
    wire_chat_search_query_check,
    wire_chat_search_scope_check,
    wire_chat_session_limit_check,
    wire_chat_session_name_check,
    wire_chat_share_expiry_check,
    wire_chat_share_guard_check,
    wire_chat_speed_tps_check,
    wire_chat_stop_state_check,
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
