# 判断: 時間は 0 以上 1000 以下の数だけを有効とする。範囲外（NaN と無限大を含む）は problems に入れ text は空文字にする。小数は四捨五入（.5 は切り上げ）で 1 桁にする。bool は数値として扱わず TypeError とする。
from decimal import Decimal, ROUND_HALF_UP

# 受け付ける時間の下限と上限（時間、両端を含む）
MIN_HOURS = 0
MAX_HOURS = 1000


# {"責務": "時間を検査し、表示用の「約 2.5 時間」の文字列を作る", "処理": "型を確認し、範囲内なら小数 1 桁に四捨五入した文字列を作る。範囲外は problems に入れ text を空にする", "引数": {"hours": "時間（float または int）。0 以上 1000 以下が有効"}, "戻り値": "ok、problems、text を持つ辞書", "エラー": {"TypeError": "hours が float か int でない（bool を含む）"}}
def hours_text_check(hours: float) -> dict:
    # 型を先に確認する。bool は int の一種だが、時間としては受け付けない
    if isinstance(hours, bool) or not isinstance(hours, (int, float)):
        raise TypeError("hours は float または int で指定してください")
    # 範囲を確認する。NaN は比較がすべて偽になるため、not で囲むと範囲外として扱われる
    # 無限大も上限や下限を外れるので、同じ判定で範囲外になる
    if not (MIN_HOURS <= hours <= MAX_HOURS):
        problem = f"時間は {MIN_HOURS} 以上 {MAX_HOURS} 以下で指定してください"
        # 範囲外では表示文字列を作らず、空文字で返す（誤った値を表示しないため）
        return {"ok": False, "problems": [problem], "text": ""}
    return {"ok": True, "problems": [], "text": _format_hours(hours)}


# 内部の整形関数。範囲内の時間を「約 X 時間」の形にする
def _format_hours(hours: float) -> str:
    # float に変換し、-0.0 を 0.0 にそろえる（0.0 を足すと負の符号が消える）
    number = float(hours) + 0.0
    # repr は float を最短の十進表記にするため、その文字列を Decimal にすると書かれた十進数どおりに丸められる（2.25 は 2.3）
    # round の偶数丸めでは 2.25 が 2.2 になるため使わず、Decimal で .5 を切り上げて 1 桁にする
    rounded = Decimal(repr(number)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    return f"約 {rounded} 時間"
