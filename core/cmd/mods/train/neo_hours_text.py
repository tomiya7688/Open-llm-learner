# 判断: 純粋関数。副作用なし。
import math


# {"責務": "学習時間を小数 1 桁の時間表示にする", "処理": "hours を小数 1 桁に整えて「N.N 時間」の文字列にする", "引数": {"hours": "時間。0 以上の有限な float（int も可、bool は不可）"}, "戻り値": "「N.N 時間」形式の文字列", "エラー": {"TypeError": "hours が数値でない、または bool", "ValueError": "hours が負、または有限でない"}}
def neo_hours_text(hours: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(hours, bool) or not isinstance(hours, (int, float)):
        raise TypeError("hours は数値で指定してください")
    # 範囲を確認する（負と無限大・非数は不可）
    if isinstance(hours, float) and not math.isfinite(hours):
        raise ValueError("hours は有限な値である必要があります")
    if hours < 0:
        raise ValueError("hours は 0 以上である必要があります")
    # 小数 1 桁に整えて表示する
    return f"{hours:.1f} 時間"
