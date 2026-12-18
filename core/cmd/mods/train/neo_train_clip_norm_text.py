# 判断: 純粋関数。副作用なし。
# {"責務": "勾配の切り取り値を「切り取り N.N」の一行にする", "処理": "float 型（int と bool を除く）であることと有限な正の値であることを確認し、小数点以下 1 桁の文字列を作る", "引数": {"clip_norm": "勾配の切り取り値。0 より大きい有限の float。int は不可"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "clip_norm が float でない（int と bool を含む）", "ValueError": "clip_norm が 0 以下、または有限でない（NaN や無限大を含む）"}}
import math


def neo_train_clip_norm_text(clip_norm: float) -> str:
    # 型を先に確認する（int は float として扱わない）
    if not isinstance(clip_norm, float):
        raise TypeError("clip_norm は float で指定してください")
    # 0 以下と有限でない値は表示の意味がないため拒否する（NaN は比較が偽になるので同時に弾ける）
    if not math.isfinite(clip_norm) or not clip_norm > 0.0:
        raise ValueError("clip_norm は 0 より大きい有限の値である必要があります")
    # 表示は小数点以下 1 桁に揃える
    return f"切り取り {clip_norm:.1f}"
