# 判断: 純粋関数。副作用なし。
# 温度が上限未満かを検査する（U9106）。温度と上限を引数で受け取り、結果を辞書で返す。
# 外部への通信・時計の参照・保存は行わない。
import math


# 数値（int または float）を float にする。bool・文字列などは拒否し、NaN も拒否する
def _check_float(value, name):
    # bool は int の仲間だが数値として扱わない
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(name + "は数値で指定してください")
    value = float(value)
    # NaN は大小が決まらないので値の誤りとして拒否する
    if math.isnan(value):
        raise ValueError(name + "は NaN にできません")
    return value


# {"責務":"温度が上限未満かを検査する","処理":"温度と上限を数値にし、上限以上なら温度が高いと記録する","引数":"temp: 現在の温度（float）、limit: 上限（float）","戻り値":"ok（bool）と problems（文字列のリスト）を持つ辞書","エラー":"数値でない、または bool の時は TypeError、NaN の時は ValueError"}
def check_thermal_limit(temp, limit):
    # 温度と上限を数値として確かめる
    temp_value = _check_float(temp, "温度")
    limit_value = _check_float(limit, "上限")
    problems = []
    # 上限ちょうども含めて、上限以上なら温度が高い
    if temp_value >= limit_value:
        problems.append("温度が高い")
    return {"ok": not problems, "problems": problems}
