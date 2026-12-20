"""code_comment_strip を呼び出す処理の配線（ユーティリティ操作の入口）。"""

import code_comment_strip

OP_NAME = "utility_code_comment_strip_op"


# {"責務": "code_comment_strip の呼び出しを受け付け、結果を result として返す", "処理": "params が dict かを確認し、text と language を取り出して除去関数へ渡す。params は変更しない", "引数": "params: dict。必須キー text（処理するコードの文字列）と language（言語名）", "戻り値": "{\"result\": code_comment_strip の戻り値}", "フィールド": "なし", "副作用": "なし", "エラー": "params が dict でない場合は TypeError。text または language キーがない場合は ValueError。除去関数の例外はそのまま送出する", "補足": "OP_NAME は操作名の固定値。入力 dict は読み取りのみ行う"}
def run(params: dict) -> dict:
    # 入力が dict でなければ型エラーにする
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください")
    # 必須キー text と language がなければ値エラーにする
    for key in ("text", "language"):
        if key not in params:
            raise ValueError("params に " + key + " が必要です")
    # 入力 dict を変更せず、除去結果だけを包んで返す
    result = code_comment_strip.code_comment_strip(params["text"], params["language"])
    return {"result": result}
