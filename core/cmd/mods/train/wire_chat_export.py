import chat_export

OP_NAME = "utility_chat_export_op"


# {"責務": "会話の一覧とタイトルを受け取り、chat_export.to_markdown で Markdown に書き出す操作を提供する", "処理": "params が辞書か検査し、messages と title の両方があるか確かめ、to_markdown を呼んで結果を markdown キーの辞書で返す。params は変更しない", "引数": "params: messages（{role, text} の一覧）と title（文字列）を含む辞書", "戻り値": "{\"markdown\": str} の辞書", "フィールド": "なし", "副作用": "なし", "エラー": "params が辞書でない時は TypeError、messages または title が欠けている時は ValueError。内容の検査は to_markdown の例外をそのまま送出する", "補足": "入力の辞書は書き換えず、要求された二つのキーだけを読む"}
def run(params: dict) -> dict:
    # 入力が辞書でなければ、キーを読めないので拒否する
    if not isinstance(params, dict):
        raise TypeError("params は辞書にしてください")

    # 必須キーが両方そろっているか確かめる（欠けていれば拒否する）
    for key in ("messages", "title"):
        if key not in params:
            raise ValueError("%s が必要です" % key)

    # 変換は chat_export に任せ、結果を markdown キーで返す
    markdown = chat_export.to_markdown(params["messages"], params["title"])
    return {"markdown": markdown}
