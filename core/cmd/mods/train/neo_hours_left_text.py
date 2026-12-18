# 判断: 残り時間は小数 1 桁で表示する。int も数値として受け付け（bool は除く）、負と有限でない値は ValueError とする。型違いは TypeError とする。
import math


# {"責務": "残り時間を小数 1 桁の日本語の一行にする", "処理": "hours を小数 1 桁に整形し「あと N.N 時間」の形で返す", "引数": {"hours": "残り時間（時間）。0 以上の有限な float（int も可）"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "hours が数値でない（bool を含む）", "ValueError": "hours が負または有限でない"}}
def neo_hours_left_text(hours: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(hours, bool) or not isinstance(hours, (int, float)):
        raise TypeError("hours は数値で指定してください")
    # 値の範囲を確認する
    if isinstance(hours, float) and not math.isfinite(hours):
        raise ValueError("hours は有限な値である必要があります")
    if hours < 0:
        raise ValueError("hours は 0 以上である必要があります")
    return f"あと {float(hours):.1f} 時間"
