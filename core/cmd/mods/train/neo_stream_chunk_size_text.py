# 判断: 文字数は len() で数える。str 以外は TypeError とし、bool は str ではないので同じく拒否する。
# {"責務": "受信した文字列の文字数を日本語の一行にする", "処理": "text の文字数を数え「N 文字受信」の形の文字列を返す", "引数": {"text": "受信した文字列（str）"}, "戻り値": "「N 文字受信」の形の文字列", "エラー": {"TypeError": "text が str でない場合"}}
def neo_stream_chunk_size_text(text: str) -> str:
    # 型を先に確認する
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    # 文字数を数えて表示用の文字列にする
    return f"{len(text)} 文字受信"
