# 判断: 純粋関数。副作用なし。4 字以下は先頭を出さず「****」だけにする。


# 表示に出す先頭の字数
_VISIBLE_CHARS = 4


# {"責務": "API キーを表示用に隠した文字列にする", "処理": "str 型を確認し、先頭 4 字に「****」を付ける。4 字以下なら先頭を出さず「****」だけにする", "引数": {"api_key": "API キー（str）"}, "戻り値": "マスクされた表示用の文字列（str）", "エラー": {"TypeError": "api_key が str でない（bool を含む）"}}
def neo_api_key_mask_text_u9015(api_key: str) -> str:
    # 型を先に確認する（str 以外は受け付けない）
    if isinstance(api_key, bool) or not isinstance(api_key, str):
        raise TypeError("api_key は str で指定してください")
    # 4 字以下は先頭を出すと全体が見えてしまうため、伏せ字だけにする
    if len(api_key) <= _VISIBLE_CHARS:
        return "****"
    return api_key[:_VISIBLE_CHARS] + "****"
