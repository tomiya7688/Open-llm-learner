# 判断: 純粋関数。副作用なし。
# 画像の指示文が空でなく、長さの上限以下かを検査する。

# 指示文の長さの上限（文字数）
PROMPT_MAX_LEN = 2000


# {"責務":"画像の指示文が空白だけでなく、上限以下の長さかを検査する","処理":"str 以外を TypeError にし、空白だけの指示文と上限を超える指示文を problems に入れる","引数":{"prompt":"画像の指示文（str）"},"戻り値":"ok（bool）と problems（str の一覧）を持つ辞書","エラー":{"TypeError":"prompt が str 以外"}}
def neo_chat_image_prompt_check(prompt: str) -> dict:
    # 型を先に確かめ、不正な型では長さや空白を調べない
    if not isinstance(prompt, str):
        raise TypeError("prompt は str で指定してください")
    # 空白だけの指示文と、上限を超えた指示文を問題として記録する
    problems = []
    if prompt.strip() == "":
        problems.append("画像の指示文が空です")
    if len(prompt) > PROMPT_MAX_LEN:
        problems.append("画像の指示文は 2000 文字以下にしてください")
    return {"ok": not problems, "problems": problems}
