# 判断: 純粋関数。副作用なし。


# {"責務": "モデルの説明書の制限の文を表示用の一行にする", "処理": "text が空文字でないことを確かめ、「制限: 文」の形の文字列を返す", "引数": {"text": "制限の文（空でない str）"}, "戻り値": "「制限: 文」の形の文字列", "エラー": {"TypeError": "text が str でない", "ValueError": "text が空文字"}}
def neo_model_card_limit_text(text: str) -> str:
    # 型を先に確認する
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    # 空文字は表示できないため拒否する
    if text == "":
        raise ValueError("text は空でない必要があります")
    return f"制限: {text}"
