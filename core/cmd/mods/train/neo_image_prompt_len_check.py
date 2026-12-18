# 判断: 「空」は空白のみの文字列も含めて判定する。文字数は len で数え、上限ちょうどは ok とする。型違い（bool を含む）は TypeError、max_len が 1 未満は ValueError とする。


# {"責務": "画像の指示文が空でなく、上限文字数以下かを確認する", "処理": "prompt が空白のみなら「指示が空」、文字数が max_len を超えれば「指示が長すぎる」を problems に入れ、どちらでもなければ ok とする", "引数": {"prompt": "指示文の文字列", "max_len": "上限の文字数。1 以上の int"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "prompt が str でない、または max_len が int でない（bool を含む）", "ValueError": "max_len が 1 未満"}}
def neo_image_prompt_len_check(prompt: str, max_len: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if not isinstance(prompt, str):
        raise TypeError("prompt は str で指定してください")
    if isinstance(max_len, bool) or not isinstance(max_len, int):
        raise TypeError("max_len は int で指定してください")
    # 値の範囲を確認する
    if max_len < 1:
        raise ValueError("max_len は 1 以上である必要があります")
    # 空白のみの指示は空として扱う
    if prompt.strip() == "":
        return {"ok": False, "problems": ["指示が空"]}
    # 文字数が上限を超えたかを確認する
    if len(prompt) > max_len:
        return {"ok": False, "problems": ["指示が長すぎる"]}
    return {"ok": True, "problems": []}
