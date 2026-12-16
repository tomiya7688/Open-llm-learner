# ボランティアの参加時間を合計する（U4418）。日付と参加時間（分）の一覧から、合計の時間を小数第一位で求める。
# 負の値と不正な型は ValueError にする。換算は Decimal で行い、小数第一位は ROUND_HALF_UP で丸める。標準ライブラリだけを使う。
# {"責務":{"module":"参加時間の合計を時間にし、小数第一位で返す"},
#  "処理":["_to_minutes: 0 以上の有限な数か検査する","total_hours: 日付と分を検査して合計し、時間に換算する"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import datetime
import math
from decimal import ROUND_HALF_UP, Decimal

# 出力の小数の桁（小数第一位）
_QUANT = Decimal("0.1")

# 1 時間の分数
_MINUTES_PER_HOUR = Decimal("60")


# {"責務":{"_to_minutes":"0 以上の有限な数（分）か検査する"},
#  "処理":["bool を除外する","数でなければ ValueError にする","有限でない値や負の値を ValueError にする"],
#  "引数":{"value":"検査する分数"},
#  "戻り値":{"Decimal":"検査済みの分数"},
#  "副作用":{"ファイル":"なし","ネットワーク":"なし"},
#  "エラー":{"ValueError":"数でない時、有限でない時、負の時"}}
def _to_minutes(value):
    # bool は int の下位型なので、先に除外する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("参加時間（分）は数で指定してください")
    if not math.isfinite(value):
        raise ValueError("参加時間（分）は有限な数で指定してください")
    if value < 0:
        raise ValueError("参加時間（分）は 0 以上にしてください")
    # 浮動小数の誤差を避けるため、文字列経由で Decimal にする
    return Decimal(str(value))


# {"責務":{"total_hours":"参加時間の合計を時間にし、小数第一位で返す"},
#  "処理":["各要素が（日付, 分）の組か検査する","日付を ISO 形式の文字列として検査する","分を合計し、60 で割って小数第一位に丸める"],
#  "引数":{"entries":"（日付の文字列 YYYY-MM-DD, 参加時間（分））の組の一覧"},
#  "戻り値":{"float":"合計の時間（小数第一位）"},
#  "副作用":{"ファイル":"なし","ネットワーク":"なし"},
#  "エラー":{"ValueError":"組の形が不正な時、日付や分が不正な時"}}
def total_hours(entries):
    if not isinstance(entries, (list, tuple)):
        raise ValueError("参加の一覧は list か tuple で指定してください")
    total = Decimal("0")
    for entry in entries:
        if not isinstance(entry, (list, tuple)) or len(entry) != 2:
            raise ValueError("参加の一覧は（日付, 分）の組で指定してください")
        day, minutes = entry
        # 日付は ISO 形式の文字列だけを受け付ける
        if not isinstance(day, str):
            raise ValueError("日付は文字列で指定してください")
        try:
            datetime.date.fromisoformat(day)
        except ValueError as exc:
            raise ValueError(f"日付の形式が不正です: {day}") from exc
        total += _to_minutes(minutes)
    # 分を時間に換算し、小数第一位で四捨五入する
    hours = (total / _MINUTES_PER_HOUR).quantize(_QUANT, rounding=ROUND_HALF_UP)
    return float(hours)
