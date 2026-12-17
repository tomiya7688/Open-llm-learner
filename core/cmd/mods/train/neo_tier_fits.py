# 判断: 階層名は 4 種の完全一致のみ受け付け（大文字小文字は区別し、未知は ValueError）。vram_gb は int と float のみ（bool は TypeError）、NaN・無限大・負の値は ValueError。VRAM が目安ちょうどの時は満たすとみなす（ok True）。
# 階層と VRAM の適合を判定する純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。

import math


# 階層ごとに必要な VRAM の目安（GB）
TIER_REQUIRED_VRAM_GB = {
    "cpu_only": 0,
    "gpu_low": 6,
    "gpu_mid": 12,
    "gpu_high": 24,
}


# {"責務":"階層に対して搭載 VRAM が目安を満たすかを判定する","処理":["tier が str か確かめ、違えば TypeError にする","tier が 4 種のどれかか確かめ、違えば ValueError にする","vram_gb が bool でない int か float か確かめ、違えば TypeError にする","vram_gb が有限で 0 以上か確かめ、違えば ValueError にする","階層の目安と比べ、目安未満なら ok を False にして問題文を入れる"],"引数":{"tier":"階層名（cpu_only・gpu_low・gpu_mid・gpu_high のいずれか）","vram_gb":"搭載 VRAM の GB 数（有限で 0 以上の int または float）"},"戻り値":{"ok":"目安を満たせば True、満たさなければ False","problems":"問題文の日本語文字列のリスト（満たす時は空リスト）"},"副作用":"なし","エラー":{"TypeError":"tier が str でない時、または vram_gb が int・float でない時（bool を含む）","ValueError":"tier が未知の階層名の時、または vram_gb が NaN・無限大・負の値の時"}}
def tier_fits(tier: str, vram_gb: float) -> dict:
    # 階層名の型と値を確かめる
    if not isinstance(tier, str):
        raise TypeError("tier は str で指定してください")
    if tier not in TIER_REQUIRED_VRAM_GB:
        raise ValueError("tier は cpu_only・gpu_low・gpu_mid・gpu_high のいずれかで指定してください")

    # VRAM の型を確かめる（bool は数値として扱わない）
    if isinstance(vram_gb, bool) or not isinstance(vram_gb, (int, float)):
        raise TypeError("vram_gb は int か float で指定してください")
    # float の時だけ NaN と無限大を除く（int は必ず有限）
    if isinstance(vram_gb, float) and not math.isfinite(vram_gb):
        raise ValueError("vram_gb は有限の値で指定してください")
    if vram_gb < 0:
        raise ValueError("vram_gb は 0 以上で指定してください")

    # 階層の目安と比べ、足りなければ問題文を入れる
    required = TIER_REQUIRED_VRAM_GB[tier]
    problems = []
    if vram_gb < required:
        problems.append(f"{tier} には VRAM {required}GB 以上が目安ですが、{vram_gb}GB です")

    return {"ok": len(problems) == 0, "problems": problems}
