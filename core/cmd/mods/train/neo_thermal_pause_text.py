# 判断: 純粋関数。副作用なし。
# 上限と現在の温度から、一時停止の文言を作る（U9107）。外部への通信・保存は行わない。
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


# {"責務":"上限と現在の温度から一時停止の文言を作る","処理":"温度が上限以上なら一時停止の文言を、未満なら正常の文言を返す","引数":"limit: 上限（float）、temp: 現在の温度（float）","戻り値":"文言（str）","エラー":"数値でない、または bool の時は TypeError、NaN の時は ValueError"}
def thermal_pause_text(limit, temp):
    # 上限と温度を数値として確かめる
    limit_value = _check_float(limit, "上限")
    temp_value = _check_float(temp, "温度")
    # 上限ちょうども含めて、上限以上なら一時停止
    if temp_value >= limit_value:
        return "温度が高いので一時停止"
    return "温度は正常"
