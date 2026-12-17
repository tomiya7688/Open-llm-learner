# Neo の資源の階層（cpu_only・gpu_low・gpu_mid・gpu_high）から既定の層構成の文字列を返す純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。
# 判断: 階層の符号は 4 種との完全一致のみ受け付け、大文字・前後の空白・空文字は未知として ValueError にする
# 判断: 符号が str でない時（None・bool・数値を含む）は TypeError にする
# 判断: 層構成は仕様の文字列をそのまま返し、M・W・G の並びや空白は変えない

from __future__ import annotations

# 階層の符号と既定の層構成の対応（仕様の値をそのまま写す）
_TIER_LAYERS = {
    "cpu_only": "MMMG",
    "gpu_low": "MMMW MMMG",
    "gpu_mid": "MMMW MMMG",
    "gpu_high": "MMMW MMMG MMMW MMMG",
}


# {"責務":{"tier_default_layers":"資源の階層の符号から既定の層構成の文字列を返す"},
#  "処理":["tier が str か確かめ、違えば TypeError にする","_TIER_LAYERS に符号があるか確かめ、無ければ ValueError にする","対応する層構成の文字列を返す"],
#  "引数":{"tier":"資源の階層の符号（cpu_only・gpu_low・gpu_mid・gpu_high のいずれか）"},
#  "戻り値":"既定の層構成の文字列（例: gpu_high なら \"MMMW MMMG MMMW MMMG\"）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"tier が str でない時","ValueError":"tier が 4 種のいずれでもない時（空文字を含む）"},
#  "補足":["戻り値は仕様の文字列と完全に一致する","gpu_low と gpu_mid は同じ層構成になる"]}
def tier_default_layers(tier: str) -> str:
    # 型を先に確かめる（bool や数値は str ではないので拒否する）
    if not isinstance(tier, str):
        raise TypeError("tier は str で指定してください")

    # 4 種の符号に完全一致するものだけを引く
    if tier not in _TIER_LAYERS:
        raise ValueError("未知の資源の階層の符号です: " + tier)
    return _TIER_LAYERS[tier]
