"""第九十六陣（検査の配線 9 件）の配信 op を trainer.OPS に並べるモジュールです。

各 op は wire_*.py の run(params) を呼び、検査の誤り（TypeError・ValueError）を
trainer.InputError に変えて返します。学習の状態には触れません。
"""

import trainer
import wire_url_scheme_check
import wire_vocab_check
import wire_vram_fit_check
import wire_vram_reserve_check
import wire_warmup_ratio_check
import wire_warmup_steps_check
import wire_weight_decay_check
import wire_window_hour_check
import wire_window_open_check

# {"責務": "検査の配線 9 件の op を trainer.OPS に並べる", "処理": "各 wire の run を包み、TypeError と ValueError を InputError に変える", "引数": "なし", "戻り値": "なし", "副作用": "OPS に鍵と関数を入れる", "エラー": "なし", "補足": "学習の状態には触れない"}
OPS = {}
_WIRES = (
    wire_url_scheme_check,
    wire_vocab_check,
    wire_vram_fit_check,
    wire_vram_reserve_check,
    wire_warmup_ratio_check,
    wire_warmup_steps_check,
    wire_weight_decay_check,
    wire_window_hour_check,
    wire_window_open_check,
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
