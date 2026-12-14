# 度分秒と十進度の換算（U2321）。緯度・経度の度分秒（DMS）と十進度（DD）を相互に換算する。
# 地図の測地系（日本測地系・世界測地系）の変換と平面直角座標は対象外で、扱わない。計算は Decimal で行い、標準ライブラリだけを使う。
# {"責務":{"module":"度分秒と十進度の換算、範囲と方位の検査、表示文の作成を行う"},
#  "処理":["_to_dec: 数を Decimal にする（bool・有限でない値を拒否する）","_check_integer: 度と分が整数かを確かめる","dms_to_decimal: 度分秒と方位から十進度を作る（南・西は負）","decimal_to_dms: 十進度から度分秒と方位と表示文を作る（秒は小数第2位）"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

# 十進度の丸めの桁（小数第6位）と、秒の丸めの桁（小数第2位）
_SIX_PLACES = Decimal("0.000001")
_TWO_PLACES = Decimal("0.01")
# 1 度は 3600 秒で、秒の小数第2位を整数にすると 360000 単位になる
_HUNDREDTHS_PER_DEGREE = 360000
# 緯度と経度の絶対値の上限（度）
_LAT_LIMIT = Decimal(90)
_LON_LIMIT = Decimal(180)
# 方位の文字と表示名の対応
_HEMISPHERE_NAMES = {"N": "北緯", "S": "南緯", "E": "東経", "W": "西経"}
# 表示文に必ず入れる注記（対象外の範囲を利用者に知らせる）
_SCOPE_NOTE = "注記: 日本測地系・世界測地系の変換と平面直角座標は対象外です。"


# {"責務":{"_to_dec":"数の値を有限の Decimal にする"},
#  "処理":["bool は数として扱わず拒否する","float は repr の文字列から作る（二進の誤差を避ける）","文字列は Decimal として読む","有限でない値を拒否する"],
#  "引数":{"value":"int・float・Decimal・数を表す文字列","name":"エラー文に出す項目名"},
#  "戻り値":"有限の Decimal",
#  "副作用":{},
#  "エラー":{"ValueError":"数でない・bool・有限でない値の場合"}}
def _to_dec(value, name):
    # bool は int の一種だが、角度としては意味がないので拒否する
    if isinstance(value, bool):
        raise ValueError(f"{name} は数で指定してください")
    if isinstance(value, Decimal):
        d = value
    elif isinstance(value, int):
        d = Decimal(value)
    elif isinstance(value, float):
        # repr なら 0.1 が 0.1 のまま Decimal になる（二進の誤差が入らない）
        d = Decimal(repr(value))
    elif isinstance(value, str):
        try:
            d = Decimal(value)
        except InvalidOperation:
            raise ValueError(f"{name} を数として読めません") from None
    else:
        raise ValueError(f"{name} は数で指定してください")
    # inf・nan は比較や換算に使えないので拒否する
    if not d.is_finite():
        raise ValueError(f"{name} は有限の数で指定してください")
    return d


# {"責務":{"_check_integer":"度と分が整数であることを確かめ、int にする"},
#  "処理":["小数部があれば拒否する","整数の int を返す"],
#  "引数":{"d":"Decimal の値","name":"エラー文に出す項目名"},
#  "戻り値":"int",
#  "副作用":{},
#  "エラー":{"ValueError":"整数でない場合"}}
def _check_integer(d, name):
    # 度と分は整数で指定する（小数の分は十進度で扱う）
    if d != d.to_integral_value():
        raise ValueError(f"{name} は整数で指定してください")
    return int(d)


# {"責務":{"dms_to_decimal":"度分秒と方位から十進度（小数第6位）を作る。南・西は負の値になる"},
#  "処理":["方位が N・S・E・W のいずれかか検査する","度と分が整数で、分が 0〜59 か検査する","秒が 0 以上 60 未満か検査する","N・S は緯度（0〜90）、E・W は経度（0〜180）として度の範囲を検査する","度分秒を十進度に換算し、上限を超えないか確かめる","小数第6位を ROUND_HALF_UP で丸める","南・西なら負の値にする（0 は負にしない）"],
#  "引数":{"degrees":"度（整数、緯度は 0〜90、経度は 0〜180）","minutes":"分（整数、0〜59）","seconds":"秒（0 以上 60 未満）","hemisphere":"方位 \"N\"・\"S\"・\"E\"・\"W\""},
#  "戻り値":"十進度の Decimal（小数第6位）",
#  "副作用":{},
#  "エラー":{"ValueError":"方位が不正、度・分・秒の型や範囲が外、または十進度が上限を超える場合"}}
def dms_to_decimal(degrees, minutes, seconds, hemisphere):
    # 方位は四つの記号のどれかでなければならない
    if not isinstance(hemisphere, str) or hemisphere not in ("N", "S", "E", "W"):
        raise ValueError("方位は N・S・E・W のどれかで指定してください")
    deg = _check_integer(_to_dec(degrees, "度"), "度")
    mins = _check_integer(_to_dec(minutes, "分"), "分")
    # 分は 0〜59 の範囲でなければならない
    if not 0 <= mins <= 59:
        raise ValueError("分は 0〜59 で指定してください")
    secs = _to_dec(seconds, "秒")
    # 秒は 0 以上 60 未満でなければならない
    if secs < 0 or secs >= 60:
        raise ValueError("秒は 0 以上 60 未満で指定してください")
    # N・S は緯度、E・W は経度として上限を決める
    limit = _LAT_LIMIT if hemisphere in ("N", "S") else _LON_LIMIT
    if deg < 0 or deg > limit:
        raise ValueError("度の範囲が外です（緯度は 0〜90、経度は 0〜180）")
    # 度分秒の合計を十進度にする（分と秒は 60 と 3600 で割る）
    total = Decimal(deg) + Decimal(mins) / 60 + secs / 3600
    # 上限を超えると（例: 90 度 1 分）緯度・経度として不正なので拒否する
    if total > limit:
        raise ValueError("度分秒の合計が上限を超えています")
    rounded = total.quantize(_SIX_PLACES, rounding=ROUND_HALF_UP)
    # 南・西は負の値にする。0 は負にしない
    if hemisphere in ("S", "W") and rounded != 0:
        return -rounded
    return rounded


# {"責務":{"decimal_to_dms":"十進度から度分秒と方位と表示文を作る。秒は小数第2位まで"},
#  "処理":["種別が lat か lon か検査する","十進度を有限の数にして範囲（緯度 ±90、経度 ±180）を検査する","絶対値を 1/100 秒の整数に丸め、度・分・秒に分ける（繰り上がりはここで処理する）","丸めた結果が 0 なら北・東とする。それ以外は符号から N・S・E・W を決める","表示文に方位名と注記を入れる"],
#  "引数":{"value":"十進度（数、符号あり）","kind":"\"lat\"（緯度）または \"lon\"（経度）"},
#  "戻り値":"{\"degrees\": 度(int), \"minutes\": 分(int), \"seconds\": 秒(Decimal・小数第2位), \"hemisphere\": 方位の文字, \"display\": 表示文}",
#  "副作用":{},
#  "エラー":{"ValueError":"種別が不正、値が数でない、または範囲（緯度 ±90、経度 ±180）の外の場合"}}
def decimal_to_dms(value, kind):
    # 種別は緯度か経度のどちらかでなければならない
    if kind not in ("lat", "lon"):
        raise ValueError("kind は \"lat\" か \"lon\" で指定してください")
    v = _to_dec(value, "十進度")
    limit = _LAT_LIMIT if kind == "lat" else _LON_LIMIT
    if abs(v) > limit:
        raise ValueError("十進度の範囲が外です（緯度は ±90、経度は ±180）")
    # 絶対値を 1/100 秒の整数に丸める（秒が 60.00 になる繰り上がりもここで済む）
    hundredths = (abs(v) * _HUNDREDTHS_PER_DEGREE).quantize(Decimal(1), rounding=ROUND_HALF_UP)
    deg, rem = divmod(int(hundredths), _HUNDREDTHS_PER_DEGREE)
    mins, sec_hundredths = divmod(rem, 6000)
    seconds = (Decimal(sec_hundredths) / 100).quantize(_TWO_PLACES)
    # 丸めた結果が 0 なら符号を付けない
    if hundredths == 0:
        positive = True
    else:
        positive = v > 0
    if kind == "lat":
        hemisphere = "N" if positive else "S"
    else:
        hemisphere = "E" if positive else "W"
    display = (
        f"{_HEMISPHERE_NAMES[hemisphere]} {deg}度{mins}分{format(seconds, '.2f')}秒。"
        f"{_SCOPE_NOTE}"
    )
    return {
        "degrees": deg,
        "minutes": mins,
        "seconds": seconds,
        "hemisphere": hemisphere,
        "display": display,
    }
