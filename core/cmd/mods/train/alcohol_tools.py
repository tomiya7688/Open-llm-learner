# 酒の度数の換算と割り水（U2403）。体積パーセントの混合・割り水の量、比重計の読みの温度補正を行う。
# 度数は体積パーセント（％）。補正量や既定の値は持たず、温度補正の表は呼び出し側が引数で渡す。
# 標準ライブラリだけを使い、計算は float で行う。
# {"責務":{"module":"度数の混合・割り水の量・比重計の読みの温度補正を行う"},
#  "処理":["_check_number: 数値を検査する","_check_abv: 度数が 0〜100 か検査する","_check_volume: 体積が 0 以上の有限の数か検査する","mix_abv: 二つの酒を混ぜた後の度数を求める","water_to_dilute: 目標の度数にするための加水量を求める","_check_table: 温度補正の表を検査する","_interpolate: 表から温度の補正量を直線補間で求める","correct_reading: 比重計の読みを基準温度に補正する"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import math


# {"責務":{"_check_number":"数値（int・float）を検査し、float にして返す"},
#  "処理":["bool を拒否する","int・float 以外を拒否する","inf・nan を拒否する","float にして返す"],
#  "引数":{"value":"検査する値","name":"エラー文に出す項目名"},
#  "戻り値":"有限の float",
#  "エラー":{"ValueError":"数でない・bool・有限でない場合"}}
def _check_number(value, name):
    # bool は int の一種だが、度数や量としては意味がないので拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数で指定してください")
    # inf・nan は計算に使えないので拒否する
    if not math.isfinite(value):
        raise ValueError(f"{name} は有限の数で指定してください")
    return float(value)


# {"責務":{"_check_abv":"度数が 0 以上 100 以下の体積パーセントかを検査する"},
#  "処理":["_check_number で数として検査する","0 未満・100 超を拒否する"],
#  "引数":{"abv":"検査する度数（％）","name":"エラー文に出す項目名"},
#  "戻り値":"検査済みの度数（float）",
#  "エラー":{"ValueError":"数でない・0〜100 の外の場合"}}
def _check_abv(abv, name):
    a = _check_number(abv, name)
    # 体積パーセントは 0〜100 の範囲に限る
    if a < 0 or a > 100:
        raise ValueError(f"{name} は 0 以上 100 以下で指定してください")
    return a


# {"責務":{"_check_volume":"体積が 0 以上の有限の数かを検査する"},
#  "処理":["_check_number で数として検査する","負の値を拒否する"],
#  "引数":{"volume":"検査する体積（L）","name":"エラー文に出す項目名"},
#  "戻り値":"検査済みの体積（float）",
#  "エラー":{"ValueError":"数でない・負の場合"}}
def _check_volume(volume, name):
    v = _check_number(volume, name)
    # 体積は負の値にならないので拒否する
    if v < 0:
        raise ValueError(f"{name} は 0 以上で指定してください")
    return v


# {"責務":{"mix_abv":"二つの酒を混ぜた後の度数（体積パーセント）を求める"},
#  "処理":["二つの体積と度数を検査する","純アルコールの量（volume * abv / 100）を合計する","合計の体積で割って度数にする"],
#  "引数":{"v1_l":"一つ目の酒の体積（L）","abv1":"一つ目の酒の度数（％）","v2_l":"二つ目の酒の体積（L）","abv2":"二つ目の酒の度数（％）"},
#  "戻り値":{"abv":"混ぜた後の度数（％）"},
#  "エラー":{"ValueError":"体積が負・度数が 0〜100 の外・両方の体積が 0 の場合"},
#  "補足":["体積の合計が 0 のときは度数が定まらないので拒否する"]}
def mix_abv(v1_l, abv1, v2_l, abv2):
    v1 = _check_volume(v1_l, "v1_l")
    a1 = _check_abv(abv1, "abv1")
    v2 = _check_volume(v2_l, "v2_l")
    a2 = _check_abv(abv2, "abv2")
    total = v1 + v2
    # 両方とも体積が 0 だと度数を割り算で求められない
    if total == 0:
        raise ValueError("体積の合計が 0 のため度数を求められません")
    # 純アルコールの量（L）の合計
    pure = v1 * a1 / 100 + v2 * a2 / 100
    return {"abv": pure / total * 100}


# {"責務":{"water_to_dilute":"現在の度数の酒を目標の度数にするために加える水の量（L）を求める"},
#  "処理":["体積と度数を検査する","目標が 0 より大きく現在以下かを検査する","純アルコールの量が変わらないとして加水後の体積を求め、差を水の量とする"],
#  "引数":{"volume_l":"現在の酒の体積（L）","abv_now":"現在の度数（％）","abv_target":"目標の度数（％）"},
#  "戻り値":{"water_l":"加える水の量（L）"},
#  "エラー":{"ValueError":"体積が負・度数が 0〜100 の外・目標が 0 以下・目標が現在より高い場合"},
#  "補足":["目標が 0 だと水の量が無限大になるので拒否する","目標と現在が同じなら水の量は 0 になる"]}
def water_to_dilute(volume_l, abv_now, abv_target):
    v = _check_volume(volume_l, "volume_l")
    now = _check_abv(abv_now, "abv_now")
    target = _check_abv(abv_target, "abv_target")
    # 目標が 0 だと水を無限に加えることになるので拒否する
    if target <= 0:
        raise ValueError("abv_target は 0 より大きい値で指定してください")
    # 割り水は度数を下げる操作なので、目標が現在より高いと拒否する
    if target > now:
        raise ValueError("目標の度数が現在の度数より高いため割り水はできません")
    # 純アルコールの量は変わらないので、加水後の体積は v * now / target になる
    final_volume = v * now / target
    return {"water_l": final_volume - v}


# {"責務":{"_check_table":"温度補正の表（温度: 補正量）を検査する"},
#  "処理":["表が空でないか検査する","各温度と補正量を数として検査する"],
#  "引数":{"table":"{温度（℃）: 補正量} の辞書"},
#  "戻り値":"温度の昇順に並べた (温度, 補正量) のリスト",
#  "エラー":{"ValueError":"表が空・辞書でない・値が数でない・有限でない場合"}}
def _check_table(table):
    if not isinstance(table, dict) or not table:
        raise ValueError("table は 1 件以上の {温度: 補正量} の辞書で指定してください")
    pairs = []
    for t, c in table.items():
        pairs.append((_check_number(t, "table の温度"), _check_number(c, "table の補正量")))
    # 直線補間のため温度の昇順に並べる
    pairs.sort(key=lambda p: p[0])
    return pairs


# {"責務":{"_interpolate":"表から指定温度の補正量を直線補間で求める"},
#  "処理":["表の温度の範囲を確かめる","表にある温度ならその補正量を返す","表にない温度は前後の二点で直線補間する"],
#  "引数":{"pairs":"温度の昇順に並んだ (温度, 補正量) のリスト","temp_c":"求める温度（℃）"},
#  "戻り値":"補正量（float）",
#  "エラー":{"ValueError":"温度が表の範囲の外の場合"},
#  "補足":["表の範囲の外へは外挿しない（補正の根拠がないため）"]}
def _interpolate(pairs, temp_c):
    lo_t, lo_c = pairs[0]
    hi_t, hi_c = pairs[-1]
    # 表の範囲の外は補正の根拠がないので拒否する
    if temp_c < lo_t or temp_c > hi_t:
        raise ValueError("温度が補正表の範囲の外です")
    # 表の各点と照合し、一致すればその補正量をそのまま返す
    for t, c in pairs:
        if t == temp_c:
            return c
    # 温度を挟む前後の二点を探して直線補間する
    for (t0, c0), (t1, c1) in zip(pairs, pairs[1:]):
        if t0 < temp_c < t1:
            return c0 + (c1 - c0) * (temp_c - t0) / (t1 - t0)
    # ここには来ない想定だが、念のため明示的に失敗させる
    raise ValueError("補正表の補間に失敗しました")


# {"責務":{"correct_reading":"比重計の読みを基準温度での値に補正する"},
#  "処理":["読みと温度を検査する","表を検査して温度順に並べる","測定温度と基準温度それぞれの補正量を直線補間で求める","読みに「測定温度の補正量 − 基準温度の補正量」を加える"],
#  "引数":{"reading":"比重計の読み","temp_c":"測定時の温度（℃）","ref_temp_c":"基準温度（℃）","table":"{温度（℃）: 補正量} の辞書。補正量は呼び出し側が与える"},
#  "戻り値":{"corrected":"基準温度に補正した読み"},
#  "エラー":{"ValueError":"読みが数でない・表が不正・温度が表の範囲の外の場合"},
#  "補足":["基準温度の補正量を引くので、表で基準温度の補正量が 0 なら読みに測定温度の補正量を加えるだけになる","表にない温度は前後の点から直線補間する"]}
def correct_reading(reading, temp_c, ref_temp_c, table):
    r = _check_number(reading, "reading")
    t = _check_number(temp_c, "temp_c")
    ref = _check_number(ref_temp_c, "ref_temp_c")
    pairs = _check_table(table)
    # 測定温度と基準温度の補正量の差を読みに加える
    correction = _interpolate(pairs, t) - _interpolate(pairs, ref)
    return {"corrected": r + correction}
