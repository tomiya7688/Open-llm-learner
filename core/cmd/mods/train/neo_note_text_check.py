# 判断: 文字数は len で数える（改行を含めてそのまま数える）。型違い（bool を含む）は TypeError とし、範囲外は {ok, problems} で返す。


# {"責務": "メモの長さが 0 文字以上 2000 文字以下かを検査する", "処理": "memo の文字数を数え、2000 以下なら ok、超えれば「メモが長すぎる」の problems を返す", "引数": {"memo": "メモ本文。str"}, "戻り値": "{ok: bool, problems: list[str]}", "エラー": {"TypeError": "memo が str でない"}, "補足": "空文字は有効（0 文字）"}
def neo_note_text_check(memo: str) -> dict:
    # 型を先に確認する
    if not isinstance(memo, str):
        raise TypeError("memo は str で指定してください")
    # 2000 文字以下なら有効とする
    if len(memo) <= 2000:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["メモが長すぎる"]}
