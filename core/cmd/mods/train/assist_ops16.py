"""第二十七陣（W65〜W72）の配信 op を trainer.OPS に並べるモジュールです。

各 op は wire_*.py の run(params) を呼び、検査の誤り（TypeError・ValueError）を
trainer.InputError に変えて返します。学習の状態には触れません。
"""

import trainer
import wire_code_comment_strip
import wire_csv_quote_balance
import wire_detect_structured_format
import wire_decision_extract
import wire_doc_diff
import wire_bracket_balance
import wire_data_contamination
import wire_char_split

# 配信 op の一覧です。キーは OP_NAME、値は入力を検査してから run を呼ぶ関数です。
OPS = {}

# 配線の一覧です。各 wire モジュールの OP_NAME と run を並べます。
_WIRES = (
    wire_code_comment_strip,
    wire_csv_quote_balance,
    wire_detect_structured_format,
    wire_decision_extract,
    wire_doc_diff,
    wire_bracket_balance,
    wire_data_contamination,
    wire_char_split,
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
