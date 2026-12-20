"""第二十四陣（W45〜W52）の配信 op を trainer.OPS に並べるモジュールです。

各 op は wire_*.py の run(params) を呼び、検査の誤り（TypeError・ValueError）を
trainer.InputError に変えて返します。学習の状態には触れません。
"""

import trainer
import wire_bad_text_repair
import wire_check_report
import wire_checkpoint_budget
import wire_checkpoint_list
import wire_corpus_dedupe
import wire_markdown_check
import wire_rule_table_sort
import wire_storage_warning

# 配信 op の一覧です。キーは OP_NAME、値は入力を検査してから run を呼ぶ関数です。
OPS = {}

# 配線の一覧です。各 wire モジュールの OP_NAME と run を並べます。
_WIRES = (
    wire_corpus_dedupe,
    wire_markdown_check,
    wire_bad_text_repair,
    wire_check_report,
    wire_rule_table_sort,
    wire_storage_warning,
    wire_checkpoint_list,
    wire_checkpoint_budget,
)


# {"責務": "wire モジュールの run を、入力の誤りを InputError に変える配信 op として包む", "処理": "run(params) を呼び、TypeError・ValueError を trainer.InputError で包み直す", "引数": "module: OP_NAME と run を持つ wire モジュール", "戻り値": "req を受け取って結果の dict を返す関数", "フィールド": "なし", "副作用": "なし", "エラー": "検査の誤りは trainer.InputError、それ以外の例外はそのまま伝える", "補足": "req はそのまま run に渡す"}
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
