# 判断: 変化量が int でも float でもない時、または bool の時は TypeError とする。nan と inf は符号も桁も決まらないため ValueError とする。絶対値が 0.00005 未満は符号を付けず「±0.0000」とする。
import math


# {"責務": "学習の変化量を符号付きの小数 4 桁の文字列にする", "処理": "型と値を検査し、絶対値が 0.00005 未満なら「±0.0000」、それ以外は符号と絶対値の小数 4 桁を返す", "引数": {"delta": "変化量。float または int（bool は不可）。有限な値"}, "戻り値": "「+0.1200」「-0.0500」「±0.0000」の形の文字列", "エラー": {"TypeError": "delta が int でも float でもない、または bool", "ValueError": "delta が nan または inf"}}
def gain_text(delta: float) -> str:
    # bool は int の仲間だが、数値として扱うと True が 1 として表示されてしまうため先に除外する
    if isinstance(delta, bool) or not isinstance(delta, (int, float)):
        raise TypeError("delta は int または float で指定してください")
    # nan と inf は符号も桁も決まらないため、表示を作る前に拒否する
    if isinstance(delta, float) and not math.isfinite(delta):
        raise ValueError("delta は有限な値である必要があります")
    # 絶対値が 0.00005 未満は小数 4 桁で 0.0000 になる。
    # ここで符号を付けると「-0.0000」のような読みにくい表示になるため、± 表記に置き換える
    if abs(delta) < 0.00005:
        return "±0.0000"
    # 符号は値の向きで決め、桁は絶対値を小数 4 桁に整形する
    # 負の値を絶対値に直してから整形するので、符号の二重表示は起きない
    sign = "+" if delta > 0 else "-"
    return f"{sign}{abs(delta):.4f}"
