# 判断: 純粋関数。副作用なし。
# {"責務":"画像の指示文を前後の空白を除き、長い場合は先頭 60 文字に「…」を付けて表示用の文字列にする","処理":"前後の空白を除去し、空なら ValueError。60 文字を超える場合は先頭 60 文字に「…」を付け、「指示: 」を前置する","引数":{"text":"画像の指示文（str）"},"戻り値":"「指示: 」で始まる表示用の str","エラー":{"TypeError":"text が str でない場合","ValueError":"前後の空白を除いた結果が空の場合"}}
def neo_chat_image_prompt_text(text):
    # 型を確認する（bool を含む str 以外は拒否する）
    if not isinstance(text, str):
        raise TypeError("text は str である必要があります")
    # 前後の空白を除き、空なら拒否する
    stripped = text.strip()
    if stripped == "":
        raise ValueError("指示文が空です")
    # 60 文字を超える場合だけ先頭 60 文字に「…」を付ける
    if len(stripped) > 60:
        stripped = stripped[:60] + "…"
    return "指示: " + stripped
