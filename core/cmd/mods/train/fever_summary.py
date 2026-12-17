# 体温の平均と発熱の回数を求める（U5317）。体温（摂氏）の一覧から平均と三十七度五分以上の回数を出す。
# 判断: 体温の入力は数値のみ受け付け、真偽値は拒否する。平均は表示のため小数第一位に丸める。
# {"責務":{"module":"体温の一覧から平均と発熱の回数を求める"},
#  "処理":["_check_temp: 体温が 30〜45 の数値か検査する","fever_summary: 合計と件数から平均を出し、37.5 以上の件数を数える"],
#  "補足":"平均は Decimal で小数第一位に四捨五入する。外部への通信・保存は行わない。"}
from decimal import Decimal, ROUND_HALF_UP

FEVER_LINE = Decimal("37.5")


# {"責務":{"_check_temp":"一つの体温が数値で 30〜45 の範囲にあるか検査する"},
#  "処理":["bool と数値以外を拒否する","Decimal に変換して範囲を検査する"],
#  "引数":{"value":"検査する体温（摂氏）"},
#  "戻り値":{"Decimal":"検査を通った体温"},
#  "エラー":"数値でない、または 30〜45 の範囲外の時は ValueError"}
def _check_temp(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("体温は数値で指定してください")
    temp = Decimal(str(value))
    if temp < 30 or temp > 45:
        raise ValueError("体温は 30 以上 45 以下で指定してください")
    return temp


# {"責務":{"fever_summary":"体温の一覧から平均と三十七度五分以上の回数を求める"},
#  "処理":["一覧が空でないか確かめ、各体温を検査する","合計÷件数を小数第一位に四捨五入する","37.5 以上の件数を数える","表示用の文字列を作る"],
#  "引数":{"temps":"体温（摂氏）の数値のリスト"},
#  "戻り値":{"平均":"平均（摂氏、小数第一位）","発熱回数":"37.5 以上の回数（整数）","表示":"例: 「平均 36.5 度、発熱 1 回」"},
#  "エラー":"一覧が空、または要素が範囲外・数値でない時は ValueError"}
def fever_summary(temps):
    if not isinstance(temps, (list, tuple)) or len(temps) == 0:
        raise ValueError("体温の一覧は 1 件以上のリストで指定してください")
    values = [_check_temp(t) for t in temps]

    # 平均を小数第一位に四捨五入する
    average = (sum(values) / len(values)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    # 三十七度五分以上を発熱とみなして数える
    fever_count = sum(1 for v in values if v >= FEVER_LINE)

    return {
        "平均": float(average),
        "発熱回数": fever_count,
        "表示": f"平均 {average} 度、発熱 {fever_count} 回",
    }
