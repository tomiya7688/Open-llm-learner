# 判断: 0.9 倍の比較は浮動小数の誤差を避けるため整数の積で行う（prompt_tokens * 10 <= context_len * 9）。超過は ValueError ではなく problems に載せる。bool は整数として扱わない。


# {"責務": "入力トークン数が文脈長の 9 割以内に収まるかを確認する", "処理": "型と範囲を確認し、入力が文脈長の 0.9 倍以下なら ok、超えたら problems に「入力が長すぎる」を入れて返す", "引数": {"prompt_tokens": "入力のトークン数。int の 0 以上", "context_len": "文脈長（トークン数）。int の 1 以上"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "どちらかが int でない（bool を含む）", "ValueError": "prompt_tokens が負、または context_len が 1 未満"}}
def neo_prompt_tokens_fit_check(prompt_tokens: int, context_len: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(prompt_tokens, bool) or not isinstance(prompt_tokens, int):
        raise TypeError("prompt_tokens は int で指定してください")
    if isinstance(context_len, bool) or not isinstance(context_len, int):
        raise TypeError("context_len は int で指定してください")
    # 値の範囲を確認する
    if prompt_tokens < 0:
        raise ValueError("prompt_tokens は 0 以上である必要があります")
    if context_len < 1:
        raise ValueError("context_len は 1 以上である必要があります")
    # 0.9 倍の比較を整数の積で行い、浮動小数の誤差を避ける
    if prompt_tokens * 10 <= context_len * 9:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["入力が長すぎる"]}
