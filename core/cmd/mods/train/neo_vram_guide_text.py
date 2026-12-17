# 判断: VRAM 容量は 0 以上の有限な int または float のみ有効とする。0 は「GPU なし」として別扱いにする。負の値・nan・inf は ValueError、bool と数値以外は TypeError にする。
# 段階の境界は下限を含む: 6 GB ちょうどは「中」、12 GB ちょうどは「高」、24 GB ちょうどは「最上位」に入る。
import math

LOW_LIMIT_GB = 6
MID_LIMIT_GB = 12
HIGH_LIMIT_GB = 24


# {"責務": "VRAM の容量から段階名を決める", "処理": "型と範囲を検査したうえで、0 を別扱いにし、6・12・24 GB の境界で段階名を選ぶ", "引数": {"vram_gb": "VRAM の容量（GB、int または float、0 以上の有限値）"}, "戻り値": "段階名の str（GPU なし、低、中、高、最上位のいずれかの表示文）", "エラー": {"TypeError": "数値でない場合（bool を含む）", "ValueError": "負の値、nan、inf の場合"}}
def vram_guide_text(vram_gb: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(vram_gb, bool) or not isinstance(vram_gb, (int, float)):
        raise TypeError("vram_gb は int か float で指定してください")
    # nan と inf は比較の結果が定まらず段階を決められないので、範囲の確認より前に弾く
    if isinstance(vram_gb, float) and not math.isfinite(vram_gb):
        raise ValueError("vram_gb は有限な値である必要があります")
    if vram_gb < 0:
        raise ValueError("vram_gb は 0 以上である必要があります")
    # 0 は GPU が無いことを表すので、段階の比較より先に返す（0 を「低」に含めないため）
    if vram_gb == 0:
        return "GPU なし"
    # 小さい段階から順に比べる。各境界は下限を含む側に入るよう < で比べる
    if vram_gb < LOW_LIMIT_GB:
        return f"低（{LOW_LIMIT_GB} GB 未満）"
    if vram_gb < MID_LIMIT_GB:
        return f"中（{LOW_LIMIT_GB}〜{MID_LIMIT_GB} GB）"
    if vram_gb < HIGH_LIMIT_GB:
        return f"高（{MID_LIMIT_GB}〜{HIGH_LIMIT_GB} GB）"
    return f"最上位（{HIGH_LIMIT_GB} GB 以上）"
