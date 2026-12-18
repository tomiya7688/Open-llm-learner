# 判断: 純粋関数。副作用なし。


# {"責務": "書き出しの版の印を「:印」の形にする", "処理": "空でない印の前に「:」を付けて返す", "引数": {"tag": "書き出しの版の印（str、空でない）"}, "戻り値": "「:印」の形の文字列（str）", "エラー": {"TypeError": "tag が str でない", "ValueError": "tag が空文字"}}
def neo_export_tag_text(tag: str) -> str:
    # 型を先に確認する（bool などは str として扱わない）
    if not isinstance(tag, str):
        raise TypeError("tag は str で指定してください")
    # 空の印は仕様どおり ValueError にする
    if tag == "":
        raise ValueError("tag は空でない必要があります")
    return ":" + tag
