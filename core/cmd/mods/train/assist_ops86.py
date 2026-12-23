"""第九十七陣（検査の配線 6 件）の配信 op を trainer.OPS に並べるモジュールです。

各 op は wire_*.py の run(params) を呼び、検査の誤り（TypeError・ValueError）を
trainer.InputError に変えて返します。学習の状態には触れません。
"""

import trainer
import wire_window_range_check
import wire_window_wrap_check
import wire_yaml_key_check
import wire_zip_entry_check
import wire_zip_name_check
import wire_zoom_range_check

# {"責務": "検査の配線 6 件の op を trainer.OPS に並べる", "処理": "各 wire の run を包み、TypeError と ValueError を InputError に変える", "引数": "なし", "戻り値": "なし", "副作用": "OPS に鍵と関数を入れる", "エラー": "なし", "補足": "学習の状態には触れない"}
OPS = {}
_WIRES = (
    wire_window_range_check,
    wire_window_wrap_check,
    wire_yaml_key_check,
    wire_zip_entry_check,
    wire_zip_name_check,
    wire_zoom_range_check,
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
    OPS[_module.OP_NAME] = _wrap(_module)
