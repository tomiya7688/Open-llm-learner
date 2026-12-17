# 判断: 文字種はひらがな・カタカナ・漢字・ASCII英数字の4種のみ数える。2種類以上が混ざった時だけ問題とし、記号や空白は種類に数えない。
# 文字種の範囲はコードポイントで判定する（ひらがな U+3040-U+309F、カタカナ U+30A0-U+30FF、漢字 U+4E00-U+9FFF）。
_RANGES = {"ひらがな": (0x3040, 0x309F), "カタカナ": (0x30A0, 0x30FF), "漢字": (0x4E00, 0x9FFF)}


# {"責務": "文字列に含まれる文字種の集合を求める", "処理": "各文字を調べ、漢字・ひらがな・カタカナの範囲に入れば種類名を、ASCII英数字なら「ASCII英数字」を集合に入れる", "引数": {"text": "調べる文字列（str）"}, "戻り値": "含まれていた文字種名の集合", "エラー": {}}
def _char_kinds(text: str) -> set:
    kinds = set()
    for ch in text:
        code = ord(ch)
        for name, (low, high) in _RANGES.items():
            if low <= code <= high:
                kinds.add(name)
                break
        else:
            # 範囲外の文字は ASCII 英数字だけを対象にする
            if ch.isascii() and ch.isalnum():
                kinds.add("ASCII英数字")
    return kinds


# {"責務": "文字列の文字種が混在していないかを判定する", "処理": "ひらがな・カタカナ・漢字・ASCII英数字のうち2種類以上含まれていれば問題ありとし、それ以外は問題なしとする", "引数": {"text": "判定する文字列（str のみ）"}, "戻り値": "ok と problems を持つ辞書。混在時は ok が False で problems に「文字種が混在」を入れる", "エラー": {"TypeError": "text が str でない"}}
def char_class_check(text: str) -> dict:
    # 型を先に確認する
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    # 2種類以上あれば混在とみなす
    if len(_char_kinds(text)) >= 2:
        return {"ok": False, "problems": ["文字種が混在"]}
    return {"ok": True, "problems": []}
