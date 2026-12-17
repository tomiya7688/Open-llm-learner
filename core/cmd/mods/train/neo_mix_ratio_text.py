# 判断: 空白は種類を問わず無視する。記号は大文字の M, W, G, A のみ受け付け、小文字や他の記号は ValueError とする。記号が 1 つも無い入力も ValueError とする。
# {"責務": "層の記号列を混合比の日本語の一行にする", "処理": "空白を取り除き、記号の出現順（初出順）に各記号の数を数えて「M:3 G:1」の形で返す", "引数": {"layers": "記号列。M, W, G, A のみからなる str（空白は無視する）"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "layers が str でない", "ValueError": "記号が 1 つも無い、または M, W, G, A 以外の記号が含まれる"}}
def mix_ratio_line(layers: str) -> str:
    # 型を確認する
    if not isinstance(layers, str):
        raise TypeError("layers は str で指定してください")
    # 空白は種類を問わず取り除く
    symbols = "".join(layers.split())
    if not symbols:
        raise ValueError("記号が 1 つもありません")
    allowed = ("M", "W", "G", "A")
    # dict は挿入順を保つため、初出順の集計になる
    counts = {}
    for symbol in symbols:
        if symbol not in allowed:
            raise ValueError(f"不明な記号です: {symbol}")
        counts[symbol] = counts.get(symbol, 0) + 1
    return " ".join(f"{symbol}:{count}" for symbol, count in counts.items())
