# 判断: 量子化ビット数は 4・8・16 の三択とし、それ以外は問題一覧で返す。bool は int として扱わず TypeError にする。
ALLOWED_QUANT_BITS = (4, 8, 16)


# {"責務": "量子化ビット数が対応値（4・8・16）かを判定する", "処理": "bits の型を確認し、4・8・16 のいずれかなら ok、それ以外は問題一覧に理由を入れて返す", "引数": {"bits": "量子化ビット数。int（bool は不可）"}, "戻り値": {"ok": "対応値なら True", "problems": "問題の一覧（ok のときは空）"}, "エラー": {"TypeError": "bits が int でない、または bool である"}, "補足": "I/O や外部呼び出しは行わない"}
def neo_quant_bits_check_u8436(bits: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(bits, bool) or not isinstance(bits, int):
        raise TypeError("bits は int で指定してください")
    # 対応値に含まれるかを確認する
    if bits in ALLOWED_QUANT_BITS:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["量子化ビット数は 4・8・16 のいずれかにしてください"]}
