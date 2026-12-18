# 判断: 形だけを見る判定で、トークンの値は保存も表示もしない。接頭辞は大文字小文字を区別する。
# {"責務": "Hugging Face トークンの形式が妥当かを判定する", "処理": "「hf_」で始まり、長さが 10 以上かを確認する。値そのものは保存・表示しない", "引数": {"token": "トークン文字列（str）"}, "戻り値": "形式が妥当なら True、そうでなければ False", "エラー": {"TypeError": "token が str でない"}}
def neo_hf_token_shape_check(token: str) -> bool:
    # 型を先に確認する
    if not isinstance(token, str):
        raise TypeError("token は str で指定してください")
    # 接頭辞と長さを確認する
    return token.startswith("hf_") and len(token) >= 10
