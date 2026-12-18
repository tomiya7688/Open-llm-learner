# 判断: 純粋関数。副作用なし。
# {"責務":"0〜1 の割合を百分率の文字列にする","処理":"割合に 100 を掛け、小数 1 桁の「N.N%」を返す","引数":"r: 割合（float 0〜1、int も可、bool は不可）","戻り値":"表示用の文字列","エラー":"型が違えば TypeError（bool を含む）、NaN や範囲外なら ValueError","補足":"副作用なし"}
import math


def neo_data_ratio_pct_text(r):
    # bool は int の一種だが割合として扱わないため先に弾く。
    if isinstance(r, bool) or not isinstance(r, (int, float)):
        raise TypeError("r は float である必要があります")
    # NaN は比較が成り立たないため、範囲の検査より前に拒否する。
    if math.isnan(r):
        raise ValueError("r は NaN にできません")
    if r < 0 or r > 1:
        raise ValueError("r は 0 以上 1 以下である必要があります")
    return f"{r * 100:.1f}%"
