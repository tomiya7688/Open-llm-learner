# 判断: 純粋関数。副作用なし。
# 説明文は空を不可、1000 字以下を可とし、問題は problems に日本語で入れる。

# 説明文の字数の上限（字）
_MAX_PROMPT_CHARS = 1000


# {"責務": "画像の説明文が使える長さかを確かめる", "処理": "空なら「説明が空」、1000 字を超えたら「説明が長すぎる」を problems に入れる。問題が無ければ ok", "引数": {"prompt": "画像の説明文。str"}, "戻り値": "{\"ok\": bool, \"problems\": [str]} の dict", "エラー": {"TypeError": "prompt が str でない（bool を含む）"}}
def neo_image_prompt_check(prompt: str) -> dict:
    # 型を先に確認する（str 以外は受け付けない）
    if not isinstance(prompt, str):
        raise TypeError("prompt は str で指定してください")
    # 空と長すぎるものを問題として集める
    problems = []
    if len(prompt) == 0:
        problems.append("説明が空")
    elif len(prompt) > _MAX_PROMPT_CHARS:
        problems.append("説明が長すぎる")
    return {"ok": not problems, "problems": problems}
