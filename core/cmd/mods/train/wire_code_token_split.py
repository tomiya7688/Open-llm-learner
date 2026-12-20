"""code_token_split を実行基盤から呼び出すための配線モジュールです。

責務: 辞書形式の入力を code_token_split.code_token_split に渡し、結果を辞書で返す。
"""

import code_token_split

OP_NAME = "utility_code_token_split_op"


# {"責務": "辞書入力を受けて code_token_split を呼び出し、字句列を返す", "処理": "params から text を取り出し code_token_split.code_token_split に渡して結果を tokens に包む。params は変更しない", "引数": "params: dict（必須キー text: str）", "戻り値": "{\"tokens\": 字句のリスト}", "フィールド": "なし", "副作用": "なし", "エラー": "params が dict でない場合は TypeError、text キーが無い場合は ValueError", "補足": "入力 dict は読み取るだけで変更しない"}
def run(params: dict) -> dict:
    # 入力の型検査: 辞書以外は受け付けない
    if not isinstance(params, dict):
        raise TypeError("params は dict である必要があります")
    # 必須キーの検査: text が無ければ値として扱えないので例外にする
    if "text" not in params:
        raise ValueError("text は必須です")
    # 元の辞書を書き換えず、text の値だけを読む
    # code_token_split は {"tokens": [...]} を返すため、中の列だけを取り出す
    result = code_token_split.code_token_split(params["text"])
    return {"tokens": result["tokens"]}
