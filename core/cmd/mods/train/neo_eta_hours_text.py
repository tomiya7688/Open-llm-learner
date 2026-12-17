# 判断: 残り時間が 0.1 時間未満（6 分未満）は「残り 6 分未満」とする。小数は 1 桁に四捨五入する（.5 は切り上げ）。bool と非数は TypeError、負または有限でない値は ValueError とする。
import math

# 「残り 6 分未満」と表示する境界（時間）
SHORT_LIMIT_HOURS = 0.1


# {"責務": "残り時間の引数を型と範囲の両面から検査する（内部用）", "処理": "bool と非数を先に TypeError にし、次に有限でない値と負の値を ValueError にする", "引数": {"hours": "検査する残り時間（時間）"}, "戻り値": "なし（問題があれば例外を送出する）", "エラー": {"TypeError": "hours が数値でない（bool を含む）", "ValueError": "hours が負または有限でない"}}
def _check_hours(hours) -> None:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(hours, bool) or not isinstance(hours, (int, float)):
        raise TypeError("hours は数値で指定してください")
    # 無限大と NaN は表示できないので先に弾く
    if isinstance(hours, float) and not math.isfinite(hours):
        raise ValueError("hours は有限な値である必要があります")
    if hours < 0:
        raise ValueError("hours は 0 以上である必要があります")


# {"責務": "小数を 1 桁に四捨五入して整数部と小数部に分ける（内部用）", "処理": "10 倍して 0.5 を足した値を切り捨て、10 で割った商と余りを返す", "引数": {"value": "0 以上の有限な数（時間）"}, "戻り値": "(整数部, 小数第1位) のタプル", "エラー": {}}
def _split_tenths(value: float) -> tuple:
    # 組み込みの round は偶数丸めになるため使わず、.5 を切り上げる
    tenths = math.floor(value * 10 + 0.5)
    # 10 で割って整数部と小数第1位を得る
    return divmod(tenths, 10)


# {"責務": "残りの時間を日本語の表示文字列にする", "処理": "0.1 時間未満は「残り 6 分未満」、それ以外は小数1桁に四捨五入して「残り約 X.X 時間」の形にする", "引数": {"hours": "残りの時間（時間）。0 以上の有限な数（int も可）"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "hours が数値でない（bool を含む）", "ValueError": "hours が負または有限でない"}}
def eta_hours_text(hours: float) -> str:
    # 引数の検査を先に行う
    _check_hours(hours)
    # 0.1 時間（6 分）未満は細かい値を出さず、下限の表示にする
    if hours < SHORT_LIMIT_HOURS:
        return "残り 6 分未満"
    # 小数1桁に整えて「残り約 X.X 時間」の形にする
    whole, frac = _split_tenths(hours)
    return f"残り約 {whole}.{frac} 時間"
