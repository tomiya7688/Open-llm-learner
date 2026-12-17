# 判断: 除去対象は「コードが 32 未満のうち改行とタブ以外」と「127（DEL）」。改行とタブは表示に必要なので残す。空文字は空文字を返す。str 以外は TypeError。値の範囲に関するエラーは出さない。
ALLOWED_CONTROL = ("\n", "\t")
CONTROL_LIMIT = 32
DEL_CODE = 127


# {"責務": "表示を壊す制御文字を文字列から取り除く", "処理": "1 文字ずつコードを見て、32 未満で改行・タブ以外、または 127 の文字を除き、残りを順に連結して返す", "引数": {"text": "元の文字列"}, "戻り値": "制御文字を除いた str", "エラー": {"TypeError": "text が str でない"}}
def ctrl_char_strip_text(text: str) -> str:
    # 型を先に確認する（bytes を通すと、文字コードの判定が意図と違うため）
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    kept = []
    for ch in text:
        code = ord(ch)
        # 改行とタブは行や区切りを保つために必要なので除外しない
        is_control = (code < CONTROL_LIMIT and ch not in ALLOWED_CONTROL) or code == DEL_CODE
        if not is_control:
            kept.append(ch)
    # 1 文字ずつ残す方式にして、結合前の文字列を書き換えないようにする
    return "".join(kept)
