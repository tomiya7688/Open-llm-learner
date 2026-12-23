"""文章の書式の既存の純粋関数 4 件（ふりがな・字幕 SRT・BibTeX・保護者の同意）の配信 op を trainer.OPS に並べるモジュールです。

wire_ruby_check・wire_srt_out_check・wire_bibtex_out_check・wire_consent_check の run(params) を呼び、検査の誤り（TypeError・ValueError）を
trainer.InputError に変えて返します。学習の状態には触れません。
"""

import trainer
import wire_bibtex_out_check
import wire_consent_check
import wire_ruby_check
import wire_srt_out_check

# {"責務": "ふりがな・字幕 SRT・BibTeX・保護者の同意の op を trainer.OPS に並べる", "処理": "wire の run を包み、TypeError と ValueError を InputError に変える", "引数": "なし", "戻り値": "なし", "副作用": "OPS に鍵と関数を入れる", "エラー": "なし", "補足": "学習の状態には触れない"}
OPS = {}
_WIRES = (
    wire_ruby_check,
    wire_srt_out_check,
    wire_bibtex_out_check,
    wire_consent_check,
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
