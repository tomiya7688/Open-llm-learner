# 判断: 文字数は len（コードポイント数）で数える。上限ちょうどは ok とする。上限は int 1 以上のみ受け付け、bool は整数として扱わない。


# {"責務": "システムプロンプトの文字数が上限以内かを確認する", "処理": "prompt の文字数を数え、max_len 以下なら ok、超えたら problems に「長すぎる」を入れる", "引数": {"prompt": "システムプロンプト。str", "max_len": "文字数の上限。int 1 以上"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]}", "エラー": {"TypeError": "prompt が str でない、または max_len が int でない（bool を含む）", "ValueError": "max_len が 1 未満"}}
def neo_system_prompt_len_check(prompt: str, max_len: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if not isinstance(prompt, str):
        raise TypeError("prompt は str で指定してください")
    if isinstance(max_len, bool) or not isinstance(max_len, int):
        raise TypeError("max_len は int で指定してください")
    # 上限の範囲を確認する
    if max_len < 1:
        raise ValueError("max_len は 1 以上である必要があります")
    # 上限以内なら問題なし、超えたら問題を一件入れる
    if len(prompt) <= max_len:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["長すぎる"]}
