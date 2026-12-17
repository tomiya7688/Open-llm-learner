# 植物の水やりの間隔を求める（U5311）。季節と鉢の素材を引数で受け取り、水やりの間隔（日）を整数で返す。
# 外部への通信・ファイルI/O・保存は行わない。
# 判断: 四捨五入は 0.5 を切り上げる（ROUND_HALF_UP）と決め、Decimal で計算して浮動小数点の誤差を避ける。
# {"責務":{"module":"季節と鉢の素材から水やりの間隔（日）を求める"},
#  "処理":["季節の基準日数と鉢の係数を表から引く","基準 × 係数を四捨五入し、最低 1 日にする"],
#  "補足":"素焼きは乾きやすいので係数 0.8、プラスチックは乾きにくいので 1.2 とする。"}
from decimal import Decimal, ROUND_HALF_UP

# 季節ごとの基準の日数（日）
_BASE_DAYS = {"春": 3, "夏": 2, "秋": 4, "冬": 7}
# 鉢の素材ごとの係数
_POT_FACTOR = {"素焼き": Decimal("0.8"), "プラスチック": Decimal("1.2")}


# {"責務":{"watering_interval_days":"季節と鉢の素材から水やりの間隔（日）を求める"},
#  "処理":["季節と素材が表にあるか確かめる","基準 × 係数を四捨五入して整数にする","最低 1 日に丸める"],
#  "引数":{"season":"春・夏・秋・冬のいずれか","pot":"素焼き・プラスチックのいずれか"},
#  "戻り値":{"days":"水やりの間隔（日・整数）"},
#  "エラー":"季節または鉢の素材が表に無い時は ValueError"}
def watering_interval_days(season, pot):
    # 表に無い季節・素材は推測せずに拒否する
    if season not in _BASE_DAYS:
        raise ValueError("季節は 春・夏・秋・冬 のいずれかにしてください")
    if pot not in _POT_FACTOR:
        raise ValueError("鉢は 素焼き・プラスチック のいずれかにしてください")
    raw = Decimal(_BASE_DAYS[season]) * _POT_FACTOR[pot]
    # 四捨五入して整数にし、最低 1 日を守る
    days = int(raw.quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    return max(days, 1)


# {"責務":{"watering_interval_label":"水やりの間隔を表示用の文字列にする"},
#  "処理":["間隔（日）を「N日ごと」の形にする"],
#  "引数":{"days":"水やりの間隔（日・整数）"},
#  "戻り値":{"label":"表示用の文字列（例: 3日ごと）"},
#  "エラー":"整数でない、または 1 未満の時は ValueError"}
def watering_interval_label(days):
    # bool は整数として扱わず、拒否する
    if isinstance(days, bool) or not isinstance(days, int) or days < 1:
        raise ValueError("間隔は 1 以上の整数（日）で指定してください")
    return f"{days}日ごと"
