"""第九十八陣（検査の新規 8 件）の配信 op を trainer.OPS に並べるモジュールです。

各 op は wire_*.py の run(params) を呼び、検査の誤り（TypeError・ValueError）を
trainer.InputError に変えて返します。学習の状態には触れません。
"""

import trainer
import wire_subtitle_timecode_order_check
import wire_translation_length_ratio_check
import wire_image_pixel_budget_check
import wire_audio_duration_limit_check
import wire_date_range_order_check
import wire_sentence_count_range_check
import wire_csv_header_unique_check
import wire_md_table_column_match_check

# {"責務": "検査の新規 8 件の op を trainer.OPS に並べる", "処理": "各 wire の run を包み、TypeError と ValueError を InputError に変える", "引数": "なし", "戻り値": "なし", "副作用": "OPS に鍵と関数を入れる", "エラー": "なし", "補足": "学習の状態には触れない"}
OPS = {}
_WIRES = (
    wire_subtitle_timecode_order_check,
    wire_translation_length_ratio_check,
    wire_image_pixel_budget_check,
    wire_audio_duration_limit_check,
    wire_date_range_order_check,
    wire_sentence_count_range_check,
    wire_csv_header_unique_check,
    wire_md_table_column_match_check,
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
