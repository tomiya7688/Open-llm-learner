# 判断: 温度が int/float 以外（bool を含む）なら TypeError。範囲外・NaN・無限大は ValueError ではなく ok False の problems で返す。境界 -50.0 と 150.0 は範囲内に含める。
import math

# 検査で受け付ける温度の下限と上限（摂氏。両端を含む）
# 理由: 測定器の表示範囲に合わせ、極端な値は誤測定として弾く
TEMP_MIN_C = -50.0
TEMP_MAX_C = 150.0

# 注意と危険の境界（摂氏）。70 以上は注意、85 以上は危険とする
# 理由: 段階の閾値を名前付きにして、判定と説明文の食い違いを防ぐ
CAUTION_FROM_C = 70.0
DANGER_FROM_C = 85.0


# {"責務": "温度（摂氏）を範囲と注意段階で検査する", "処理": "型を確認し、非有限・範囲外は problems を付けて返す。範囲内なら 70 未満を正常、85 未満を注意、85 以上を危険とする", "引数": {"temp_c": "温度（摂氏）。int または float（bool は不可）"}, "戻り値": "ok、problems、level を持つ辞書。範囲外や非有限のとき level は空文字", "エラー": {"TypeError": "temp_c が int または float でない（bool を含む）"}}
def check_temp_celsius(temp_c: float) -> dict:
    # 型を先に確認する。bool は int の派生なので、数値扱いさせないため明示的に除外する
    if isinstance(temp_c, bool) or not isinstance(temp_c, (int, float)):
        raise TypeError("temp_c は int または float で指定してください")
    # NaN と無限大は大小比較が成り立たず、範囲判定が不定になるため先に弾く
    if not math.isfinite(temp_c):
        return _invalid_result("温度は有限な数値である必要があります")
    # 範囲外は例外にせず problems で返す（表示や記録で扱うため、処理を止めない）
    if temp_c < TEMP_MIN_C or temp_c > TEMP_MAX_C:
        return _invalid_result(f"温度は {TEMP_MIN_C} 以上 {TEMP_MAX_C} 以下で指定してください")
    # 段階は下限を含み上限を含まない形で切る。70.0 は注意、85.0 は危険になる
    if temp_c < CAUTION_FROM_C:
        level = "正常"
    elif temp_c < DANGER_FROM_C:
        level = "注意"
    else:
        level = "危険"
    return {"ok": True, "problems": [], "level": level}


# {"責務": "範囲外・非有限の応答を一つの形にまとめる", "処理": "ok を False、problems に一件の文を入れ、level を空文字にした辞書を作る", "引数": {"message": "問題の内容を表す日本語の文"}, "戻り値": "ok、problems、level を持つ辞書", "エラー": {}}
def _invalid_result(message: str) -> dict:
    # 段階は決められないので空文字にする。呼び出し側は ok を先に見る前提
    return {"ok": False, "problems": [message], "level": ""}
