# 時刻帯の差と時刻の変換。標準ライブラリのみで、夏時間は扱わない。
# {"責務":{"module":"都市名と UTC オフセット（時間単位）の表から、時差の計算と時刻の変換を行う"},
#  "処理":["名前は NFKC と空白の除去で揃えてから照合する","オフセットは Decimal で計算し、誤差を出さない","日をまたぐ変換は day_shift（-1/0/1）で返す"],
#  "補足":"表は呼び出し側が offsets として渡す。この模組は実在の時刻帯の知識を持たない。"}
import re
import unicodedata
from decimal import Decimal, InvalidOperation

MIN_OFFSET = Decimal("-12")  # 許すUTC オフセットの下限（時間）
MAX_OFFSET = Decimal("14")  # 許すUTC オフセットの上限（時間）
MAX_GAP = Decimal("24")  # 変換で許す二つの時刻帯の差の上限（時間）
MINUTES_PER_DAY = 1440  # 一日の分数


# {"責務":{"_normalize_name":"都市名を NFKC で揃え、空白をすべて除いた照合用の文字列にする"},
#  "引数":{"name":"表の名前、または問い合わせの名前"},
#  "戻り値":"照合用の文字列",
#  "エラー":"文字列でない場合や空になる場合は ValueError"}
def _normalize_name(name):
    # 文字列以外は照合できないので、ここで弾く
    if not isinstance(name, str):
        raise ValueError("都市名は文字列で指定してください")
    # 全角と半角の差を NFKC で揃え、空白の差を無視する
    text = re.sub(r"\s+", "", unicodedata.normalize("NFKC", name))
    if not text:
        raise ValueError("都市名が空です")
    return text


# {"責務":{"_to_offset":"UTC オフセットを Decimal にし、範囲を確かめる"},
#  "引数":{"value":"整数・小数・Decimal のいずれかの UTC オフセット（時間単位）"},
#  "戻り値":"Decimal の UTC オフセット",
#  "エラー":"数値でない・有限でない・範囲外は ValueError"}
def _to_offset(value):
    # bool は int の仲間だが、時差としては意味が無いので除く
    if isinstance(value, bool) or not isinstance(value, (int, float, Decimal)):
        raise ValueError("UTC オフセットは数値で指定してください")
    try:
        # float の誤差を避けるため、文字列経由で Decimal にする
        offset = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError("UTC オフセットを読めません") from exc
    # 有限でない値は大小比較ができないので、先に弾く
    if not offset.is_finite() or not MIN_OFFSET <= offset <= MAX_OFFSET:
        raise ValueError("UTC オフセットは -12 以上 14 以下にしてください")
    return offset


# {"責務":{"_lookup":"表から名前の UTC オフセットを取り出す"},
#  "処理":["表の名前を照合用の文字列に直す","同じ照合用の名前が二つあれば誤りとする","問い合わせの名前を探す"],
#  "引数":{"name":"問い合わせの都市名","offsets":"{都市名: UTC 差（時間単位）} の辞書"},
#  "戻り値":"Decimal の UTC オフセット",
#  "エラー":"表が辞書でない・表の名前が重複・表にない名前は ValueError"}
def _lookup(name, offsets):
    if not isinstance(offsets, dict):
        raise ValueError("offsets は辞書で指定してください")
    key = _normalize_name(name)
    table = {}
    for raw_name, raw_value in offsets.items():
        normalized = _normalize_name(raw_name)
        # 空白や全角の差で同じ名前になる項目は、どちらを使うか決められないので誤りにする
        if normalized in table:
            raise ValueError("offsets の名前が重複しています")
        table[normalized] = _to_offset(raw_value)
    if key not in table:
        raise ValueError("時刻帯の表にない名前です: " + name.strip())
    return table[key]


# {"責務":{"_format_hours":"時間の絶対値を、末尾の 0 を除いた文字列にする"},
#  "引数":{"value":"Decimal の時間"},
#  "戻り値":"表示用の文字列（例: 5.5, 9）"}
def _format_hours(value):
    text = format(abs(value), "f")
    # 小数点がある時だけ末尾の 0 と小数点を除く（10 の 0 を消さないため）
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text


# {"責務":{"time_difference":"二つの時刻帯の差を、a から見た b の時間として返す"},
#  "処理":["両方の名前を表から引く","差は b の UTC オフセットから a の UTC オフセットを引いて求める","正は b が進み、負は b が遅れることを日本語の 1 行にする"],
#  "引数":{"zone_a":"基準の都市名","zone_b":"比べる都市名","offsets":"{都市名: UTC 差（時間単位）} の辞書"},
#  "戻り値":"{\"hours\": Decimal の時差, \"display\": 日本語の 1 行}",
#  "エラー":"表にない名前・不正なオフセットは ValueError"}
def time_difference(zone_a, zone_b, offsets):
    off_a = _lookup(zone_a, offsets)
    off_b = _lookup(zone_b, offsets)
    hours = off_b - off_a
    name_a = zone_a.strip()
    name_b = zone_b.strip()
    # 同じ時刻帯は符号を付けず、別の文を返す
    if hours == 0:
        display = name_a + "と" + name_b + "の時刻は同じです"
    elif hours > 0:
        display = name_a + "から見て" + name_b + "は" + _format_hours(hours) + "時間進んでいます"
    else:
        display = name_a + "から見て" + name_b + "は" + _format_hours(hours) + "時間遅れています"
    return {"hours": hours, "display": display}


# {"責務":{"convert_time":"ある時刻帯の時刻を、別の時刻帯の時刻に直す"},
#  "処理":["時と分の範囲を確かめる","二つの UTC オフセットの差を分にする","合計の分を一日の分数で割り、日の移動と時分に分ける"],
#  "引数":{"hour":"時（0 以上 23 以下の整数）","minute":"分（0 以上 59 以下の整数）","from_offset":"元の UTC オフセット（時間単位）","to_offset":"変換先の UTC オフセット（時間単位）"},
#  "戻り値":"{\"hour\": 時, \"minute\": 分, \"day_shift\": -1/0/1 の日の移動}",
#  "エラー":"時・分・オフセットが範囲外、差が 24 時間を超える、1 分単位に割り切れない場合は ValueError"}
def convert_time(hour, minute, from_offset, to_offset):
    if isinstance(hour, bool) or not isinstance(hour, int) or not 0 <= hour <= 23:
        raise ValueError("時は 0 以上 23 以下の整数にしてください")
    if isinstance(minute, bool) or not isinstance(minute, int) or not 0 <= minute <= 59:
        raise ValueError("分は 0 以上 59 以下の整数にしてください")
    src = _to_offset(from_offset)
    dst = _to_offset(to_offset)
    gap = dst - src
    # 差が 24 時間以内なら、day_shift は -1/0/1 に収まる
    if abs(gap) > MAX_GAP:
        raise ValueError("時刻帯の差は 24 時間以内にしてください")
    shift_minutes = gap * 60
    # 分単位に割り切れない差は、時刻を正確に表せないので誤りにする
    if shift_minutes != shift_minutes.to_integral_value():
        raise ValueError("時差は 1 分単位で指定してください")
    total = hour * 60 + minute + int(shift_minutes)
    # 負の値も含めて床除算にし、日の移動を正しく求める
    day_shift = total // MINUTES_PER_DAY
    rest = total % MINUTES_PER_DAY
    return {"hour": rest // 60, "minute": rest % 60, "day_shift": day_shift}
