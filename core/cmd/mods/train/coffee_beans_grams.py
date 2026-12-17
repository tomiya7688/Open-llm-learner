# 判断: 濃さは「薄い」「普通」「濃い」の三種に限り、それ以外は拒否する。表示は「36.0 g」の形（小数第一位まで）。試験を固定するため、入力はすべて引数で受け取る。
# コーヒー豆の量を求める（U5403）。杯数と濃さから豆の量（グラム）を求める。
# 外部への通信・ファイルの読み書き・現在日時の取得は行わない。
# {"責務":{"module":"杯数と濃さから豆の量（グラム）を求める"},
#  "処理":["_STRENGTH_COEFFICIENT: 濃さごとの係数を持つ","coffee_beans_grams: 杯数と濃さを確かめ、式で豆の量を求めて小数第一位に四捨五入する"],
#  "補足":"式は 豆 = 杯数 × 10 × 係数。係数は薄い 0.9、普通 1.0、濃い 1.2。杯数は 1〜12 の整数。"}
from decimal import Decimal, ROUND_HALF_UP

# 濃さごとの係数（判断: 設計書の値をそのまま Decimal で持つ）
_STRENGTH_COEFFICIENT = {
    "薄い": Decimal("0.9"),
    "普通": Decimal("1.0"),
    "濃い": Decimal("1.2"),
}


# {"責務":{"coffee_beans_grams":"杯数と濃さから豆の量（グラム）を求め、表示の形を添えて返す"},
#  "処理":["杯数が 1〜12 の整数か確かめる","濃さが薄い・普通・濃いのいずれか確かめる","Decimal で 杯数 × 10 × 係数 を求める","小数第一位に四捨五入する","値と表示の文字列を辞書にして返す"],
#  "引数":{"cups":"杯数、1〜12 の整数","strength":"濃さ、「薄い」「普通」「濃い」のいずれか"},
#  "戻り値":{"値":"豆の量（グラム、小数第一位まで）の float","表示":"「36.0 g」の形の文字列"},
#  "エラー":"杯数が整数でない・範囲外、または濃さが未知の時は ValueError",
#  "補足":["真偽値は整数として扱わず拒否する","四捨五入は ROUND_HALF_UP（0.5 は切り上げ）"]}
def coffee_beans_grams(cups, strength):
    # 真偽値は整数として扱わず、範囲外の杯数も拒否する
    if isinstance(cups, bool) or not isinstance(cups, int) or not (1 <= cups <= 12):
        raise ValueError("杯数は 1〜12 の整数で指定してください")
    # 未知の濃さは係数が分からないので拒否する
    if strength not in _STRENGTH_COEFFICIENT:
        raise ValueError("濃さは「薄い」「普通」「濃い」のいずれかで指定してください")

    # 杯数 × 10 × 係数 で豆の量（グラム）を求める
    grams = Decimal(cups) * 10 * _STRENGTH_COEFFICIENT[strength]
    # 小数第一位に四捨五入して float にする
    value = float(grams.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))

    return {"値": value, "表示": f"{value:.1f} g"}
