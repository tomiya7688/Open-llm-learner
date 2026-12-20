"""bilingual_pair_check を呼び出す処理の配線（ユーティリティ操作の入口）。"""

import bilingual_pair_check

OP_NAME = "utility_bilingual_pair_op"


# {"責務": "bilingual_pair_check の呼び出しを受け付け、結果を problems として返す", "処理": "params が dict かを確認し、pairs を取り出して検査関数へ渡す。params は変更しない", "引数": "params: dict。必須キー pairs（2要素の組の列）", "戻り値": "{\"problems\": bilingual_pair_check の戻り値}", "フィールド": "なし", "副作用": "なし", "エラー": "params が dict でない場合は TypeError。pairs キーがない場合は ValueError。検査関数の例外はそのまま送出する", "補足": "OP_NAME は操作名の固定値。入力 dict は読み取りのみ行う"}
def run(params: dict) -> dict:
    # 入力が dict でなければ型エラーにする
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください")
    # 必須キー pairs がなければ値エラーにする
    if "pairs" not in params:
        raise ValueError("params に pairs が必要です")
    # 入力 dict を変更せず、検査結果だけを包んで返す
    result = bilingual_pair_check.bilingual_pair_check(params["pairs"])
    return {"problems": result}
