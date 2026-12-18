# 判断: 純粋関数。副作用なし。
# 第十七陣（U9085）の設定値の範囲検査。下限と上限の間（両端含む）かを確かめる。
# {"責務":{"module":"設定値が下限と上限の間にあるかを検査する"}}

import math


# {"責務":"設定値が下限と上限の間（両端含む）かを検査する","処理":["値と両端がすべて float かを確かめる","下限が上限より大きければ拒否する","下限以上かつ上限以下なら問題なし、外れたら「値が範囲外」を入れる"],"引数":{"value":"設定の値（float）","low":"下限（float）","high":"上限（float）"},"戻り値":"{\"ok\": bool, \"problems\": [str]}","エラー":"float 以外（int や bool を含む）は TypeError。下限が上限より大きい時は ValueError"}
def neo_settings_value_range_check(value, low, high):
    # int は float と別の型として扱い、bool は int と同じく拒否する
    if type(value) is not float or type(low) is not float or type(high) is not float:
        raise TypeError("value、low、high は float で指定してください")
    if math.isnan(low) or math.isnan(high):
        raise ValueError("下限と上限には NaN を指定できません")
    if low > high:
        raise ValueError("下限は上限以下で指定してください")

    # 両端を含むので、下限ちょうどと上限ちょうどは ok になる
    if low <= value <= high:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["値が範囲外"]}
