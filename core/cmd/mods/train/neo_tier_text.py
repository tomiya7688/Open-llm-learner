# 資源の階層の符号を日本語の名前にする純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。
# 判断: 階層の符号は cpu_only・gpu_low・gpu_mid・gpu_high の 4 種だけを受け付け、大文字小文字や前後の空白は補正せず、それ以外は ValueError にする

from __future__ import annotations


# 階層の符号から日本語の名前への対応表
TIER_LABELS = {
    "cpu_only": "CPU のみ",
    "gpu_low": "GPU（低）",
    "gpu_mid": "GPU（中）",
    "gpu_high": "GPU（高）",
}


# {"責務":{"tier_label":"資源の階層の符号を日本語の名前にする"},
#  "処理":["tier が str か確かめ、違えば TypeError にする","対応表に無い符号なら ValueError にする","対応表から日本語の名前を返す"],
#  "引数":{"tier":"階層の符号（cpu_only・gpu_low・gpu_mid・gpu_high のどれか）"},
#  "戻り値":{"label":"日本語の名前（例: cpu_only なら CPU のみ）"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"tier が str でない時","ValueError":"tier が 4 種の符号のどれでもない時"},
#  "補足":["対応表 TIER_LABELS は読み取り専用として扱う"]}
def tier_label(tier: str) -> str:
    # 型を確かめる
    if not isinstance(tier, str):
        raise TypeError("tier は str で指定してください")

    # 対応表に無い符号は拒否する
    if tier not in TIER_LABELS:
        raise ValueError("未知の階層の符号です: " + tier)

    # 対応表から日本語の名前を返す
    return TIER_LABELS[tier]
