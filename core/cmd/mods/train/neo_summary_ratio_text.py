# 判断: 純粋関数。副作用なし。
# 要約の比（0〜1 の数）を「NN% に要約」の文字にする（U9071）。
import math


# {"責務":"要約の比を「NN% に要約」の文字にする","処理":["型と範囲を確かめる","百分率にして四捨五入する","文字にする"],"引数":{"ratio":"要約の比（float 0〜1）"},"戻り値":"「NN% に要約」の文字列","エラー":"型が違う、または bool の時は TypeError。範囲外（NaN を含む）の時は ValueError"}
def neo_summary_ratio_text(ratio):
    # bool は int の仲間だが、比としては扱わない
    if isinstance(ratio, bool) or not isinstance(ratio, (int, float)):
        raise TypeError("ratio は float（0〜1）で指定してください")
    # NaN は比較が偽になるため、範囲の判定で同時に弾く
    if not (0 <= ratio <= 1):
        raise ValueError("ratio は 0 以上 1 以下にしてください")
    # 四捨五入は 0.5 を切り上げる側にそろえる（round の偶数丸めは使わない）
    percent = math.floor(ratio * 100 + 0.5)
    return f"{percent}% に要約"
