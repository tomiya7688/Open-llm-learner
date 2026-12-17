# Neo のライセンス符号を、表示用の日本語表記の名前に変える純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。
# 判断: 符号は完全一致で照合し、大文字・小文字や前後の空白の違いは別の符号として ValueError にする
# 判断: 対応表にない符号（空文字を含む）は既定の名前に置き換えず、ValueError にする

# ライセンス符号から表示名への対応表（仕様の 4 件だけを置く）
_LICENSE_LABELS = {
    "apache-2.0": "Apache-2.0",
    "mit": "MIT",
    "cc-by-4.0": "CC BY 4.0",
    "unknown": "ライセンス不明",
}


# {"責務":{"license_label":"ライセンスの符号を表示用の名前に変える"},
#  "処理":["code が str でなければ TypeError にする","対応表にある符号なら表示名を返す","対応表にない符号は ValueError にする"],
#  "引数":{"code":"ライセンスの符号（apache-2.0, mit, cc-by-4.0, unknown のいずれか）"},
#  "戻り値":"表示用の名前（str）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"code が str でない時","ValueError":"対応表にない符号の時"},
#  "補足":["対応表は apache-2.0→Apache-2.0、mit→MIT、cc-by-4.0→CC BY 4.0、unknown→ライセンス不明 の 4 件"]}
def license_label(code: str) -> str:
    # 照合の前に型を確かめ、str でなければ TypeError にする
    if not isinstance(code, str):
        raise TypeError("code は str である必要があります")
    # 対応表にない符号は ValueError にする
    if code not in _LICENSE_LABELS:
        raise ValueError(f"未知のライセンス符号です: {code!r}")
    return _LICENSE_LABELS[code]
