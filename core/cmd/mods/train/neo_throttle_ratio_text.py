# 判断: 純粋関数。副作用なし。
import math


# {"責務":"使う割合を「NN% まで使う」の文言にする","処理":"数値型を確認し、0〜1 の範囲を見てから百分率に直す。小数第1位で四捨五入して整数にする","引数":{"ratio":"使う割合（float、0〜1）"},"戻り値":"「NN% まで使う」の文言（str）","エラー":{"TypeError":"ratio が数値型でない（bool を含む）","ValueError":"ratio が 0〜1 の範囲外、または NaN"}}
def neo_throttle_ratio_text(ratio: float) -> str:
    # 型を先に確認する（bool は int 扱いになるため除外する）
    if isinstance(ratio, bool) or not isinstance(ratio, (int, float)):
        raise TypeError("ratio は float で指定してください")
    # 否定形の比較にすると NaN も範囲外として弾ける
    if not (0.0 <= ratio <= 1.0):
        raise ValueError("ratio は 0〜1 の範囲で指定してください")
    # 四捨五入（0.5 は切り上げ）で整数の百分率にする
    percent = math.floor(ratio * 100 + 0.5)
    return f"{percent}% まで使う"
