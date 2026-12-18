# 判断: 純粋関数。副作用なし。


# {"責務": "添付の名前を表示用の短い文にする", "処理": "前後の空白を取り、40 文字を超える時は先頭 39 文字に「…」を付けて 40 文字以内にする", "引数": {"name": "添付の名前（str）"}, "戻り値": "表示用の名前（str）", "エラー": {"TypeError": "str 以外"}}
def neo_chat_attachment_name_text(name: str) -> str:
    # str 以外は名前として扱わず型エラーにする
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 前後の空白は表示しない
    trimmed = name.strip()
    # 40 文字以内ならそのまま返す
    if len(trimmed) <= 40:
        return trimmed
    # 省略記号 1 文字を含めて 40 文字にする
    return trimmed[:39] + "…"
