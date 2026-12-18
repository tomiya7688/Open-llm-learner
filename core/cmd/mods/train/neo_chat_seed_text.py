# 判断: 純粋関数。副作用なし。None は「種なし」、0 以上の整数は「種 N」にする。


# {"責務": "乱数の種を表示用の文字列にする", "処理": "None なら「種なし」、int なら負は ValueError、0 以上なら「種 N」にする", "引数": {"seed": "乱数の種（int 0 以上、または None）"}, "戻り値": "表示用の文字列（str）", "エラー": {"TypeError": "seed が int でも None でもない（bool を含む）", "ValueError": "seed が負の整数"}}
def neo_chat_seed_text(seed: int | None) -> str:
    # None は種を指定しない意味なので、先に扱う
    if seed is None:
        return "種なし"
    # bool は int の一種だが、種の値としては受け付けない
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise TypeError("seed は int か None で指定してください")
    if seed < 0:
        raise ValueError("seed は 0 以上で指定してください")
    return f"種 {seed}"
