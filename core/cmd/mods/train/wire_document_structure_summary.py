#!/usr/bin/env python3
# document_structure_summary を業務のオペレーション（params の辞書を受け取る形）として呼び出す薄い接続層。判定ロジックは持たず、入力の検査と結果の包み直しだけを行う。

import document_structure_summary as _dss

# オペレーション名（呼び出し側が識別に使う固定値）
OP_NAME = "utility_document_structure_summary_op"


# {"責務": "文字列の形式・括弧・言語・行数・文字数の要約を、params 辞書から呼び出して結果を辞書で返す", "処理": "params が辞書か確かめ、text キーの存在を確かめ、document_structure_summary を呼び、結果を summary キーに入れて返す", "引数": "params: text キーを持つ辞書（text は文字列）", "戻り値": "{\"summary\": document_structure_summary の戻り値の辞書}", "フィールド": "なし", "副作用": "なし", "エラー": "params が辞書でない時は TypeError、text キーが無い時は ValueError。text の型や空文字列の検査は document_structure_summary が TypeError・ValueError を出す", "補足": "params は読み取るだけで変更しない。text の値はそのまま document_structure_summary に渡す"}
def run(params: dict) -> dict:
    # 辞書以外は受け付けない
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください")
    # 必須キー text が無ければ ValueError を出す
    if "text" not in params:
        raise ValueError("params に text キーが必要です")
    # 入力辞書は変更せず、要約結果を新しい辞書に包んで返す
    summary = _dss.document_structure_summary(params["text"])
    return {"summary": summary}
