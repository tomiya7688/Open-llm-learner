# 判断: 対応するビット数は 2, 4, 8, 16 のみとする。bool は int として扱わず TypeError とし、未知の値は ValueError とする。
ALLOWED_BITS = (2, 4, 8, 16)


# {"責務": "量子化のビット数を「4 ビット量子化」の表示用文字列にする", "処理": "bool を除く int か確認してから対応済みのビット数か調べ、合っていれば「N ビット量子化」の文字列を返す", "引数": {"bits": "量子化のビット数（int）。2, 4, 8, 16 のいずれか"}, "戻り値": "「N ビット量子化」の形の文字列", "エラー": {"TypeError": "bits が int でない（bool を含む）", "ValueError": "bits が 2, 4, 8, 16 のいずれでもない"}}
def quant_bits_text(bits: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(bits, bool) or not isinstance(bits, int):
        raise TypeError("bits は int で指定してください")
    # 対応済みのビット数かを確認する
    if bits not in ALLOWED_BITS:
        raise ValueError("bits は 2, 4, 8, 16 のいずれかである必要があります")
    return f"{bits} ビット量子化"
