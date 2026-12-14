# 植栽の株数の計算（U2322）。面積や縦横の長さと、株間・条間から格子状に植えられる株数と必要な苗の数を求める。
# 株数は (長さ÷間隔) の切り捨てに 1 を足して数える（両端の株を含む）。余裕率は含まない。計算は Decimal で行い、標準ライブラリだけを使う。
# {"責務":{"module":"植栽の格子状の株数と必要な苗の数を求める"},
#  "処理":["_to_dec: 数値を検査して Decimal にする","_to_pos_dec: 正の有限の数を要求する","_grid: 長さ・間隔から株数・条数・1条あたりの株数を求める","plant_count_rect: 縦横の長さから格子状の株数を求める","plant_count: 面積から正方形の圃場とみなして株数を求める"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
from decimal import ROUND_FLOOR, Decimal, InvalidOperation, localcontext

# 途中計算の有効桁数（割り算の丸めで整数部分がずれないように広く取る）
_PREC = 60


# {"責務":{"_to_dec":"数値を検査して Decimal にする"},
#  "処理":["bool は数として扱わない","float は repr の文字列から作る（二進の誤差を避ける）","有限でない値を拒否する"],
#  "引数":{"value":"int・float・Decimal・数を表す文字列","name":"エラー文に出す項目名"},
#  "戻り値":"有限の Decimal",
#  "エラー":{"ValueError":"数でない・bool・有限でない（inf や nan）場合"}}
def _to_dec(value, name):
    # bool は int の一種だが、長さや株数の入力としては意味がないので拒否する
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
    # inf・nan は計算や比較に使えないので拒否する
    if not d.is_finite():
        raise ValueError(f"{name} は有限の数で指定してください")
    return d


# {"責務":{"_to_pos_dec":"正の有限の数を Decimal にする"},
#  "処理":["_to_dec で数として検査する","0 以下の値を拒否する"],
#  "引数":{"value":"数として扱える値","name":"エラー文に出す項目名"},
#  "戻り値":"正の有限の Decimal",
#  "エラー":{"ValueError":"数でない・bool・有限でない・0 以下の場合"}}
def _to_pos_dec(value, name):
    d = _to_dec(value, name)
    # 面積・長さ・間隔は 0 や負にならない（0 では割り算ができない）
    if d <= 0:
        raise ValueError(f"{name} は 0 より大きい数で指定してください")
    return d


# {"責務":{"_grid":"長さ・幅と株間・条間から格子状の株数を求める"},
#  "処理":["株間が長さより大きい場合は株が 0 になるので拒否する","条間が幅より大きい場合も同様に拒否する","1 条あたりの株数を (長さ÷株間) の切り捨て＋1 で求める","条数を (幅÷条間) の切り捨て＋1 で求める","株数を 条数 × 1 条あたりの株数 とする"],
#  "引数":{"length":"長さ（m、正の Decimal）","width":"幅（m、正の Decimal）","spacing":"株間（m、正の Decimal）","row_spacing":"条間（m、正の Decimal）"},
#  "戻り値":{"count":"株数（int）","rows":"条数（int）","per_row":"1 条あたりの株数（int）"},
#  "エラー":{"ValueError":"株間が長さより大きい、または条間が幅より大きい場合"}}
def _grid(length, width, spacing, row_spacing):
    # 株間が長さより大きいと、1 条に株を置けないので拒否する
    if spacing > length:
        raise ValueError("株間が長さより大きいため、株が 0 になります")
    # 条間が幅より大きいと、条を置けないので拒否する
    if row_spacing > width:
        raise ValueError("条間が幅より大きいため、株が 0 になります")
    with localcontext() as ctx:
        ctx.prec = _PREC
        # 端の株を含めるため、切り捨てた間隔の数に 1 を足す
        per_row = int((length / spacing).to_integral_value(rounding=ROUND_FLOOR)) + 1
        rows = int((width / row_spacing).to_integral_value(rounding=ROUND_FLOOR)) + 1
    return {"count": rows * per_row, "rows": rows, "per_row": per_row}


# {"責務":{"_display":"株数と苗の数を説明する 1 行の表示文を作る"},
#  "処理":["株数と条数・1 条あたりの株数を文に入れる","苗の数は株数と同じで余裕率を含まないことを明記する"],
#  "引数":{"result":"_grid の戻り値"},
#  "戻り値":"日本語の 1 行の表示文",
#  "エラー":{}}
def _display(result):
    return (
        f"株数は {result['count']} 株です（{result['rows']} 条 × 1 条あたり {result['per_row']} 株）。"
        f"必要な苗の数は {result['count']} 本です（余裕率は含みません）。"
    )


# {"責務":{"plant_count_rect":"縦横の長さと株間・条間から、格子状に植えられる株数と必要な苗の数を求める"},
#  "処理":["長さ・幅・株間・条間を正の数として検査する","_grid で 1 条あたりの株数と条数を求め、株数を両者の積にする","苗の数を株数と同じにする（余裕率なし）","利用者向けの表示文を作る"],
#  "引数":{"length_m":"長さ（m、正の数。株間を取る方向）","width_m":"幅（m、正の数。条間を取る方向）","spacing_m":"株間（m、正の数）","row_spacing_m":"条間（m、正の数）"},
#  "戻り値":{"count":"株数（int、切り捨て）","rows":"条数（int）","per_row":"1 条あたりの株数（int）","display":"株数と苗の数を書いた 1 行の表示文"},
#  "エラー":{"ValueError":"負・ゼロ・数でない・bool・有限でない値、または株間が長さより大きい・条間が幅より大きい場合"}}
def plant_count_rect(length_m, width_m, spacing_m, row_spacing_m):
    """縦横の長さから格子状の株数を求める。

    端の株の扱い: 株は長さの両端に植えるものとし、(長さ÷株間) を切り捨てた数に 1 を足します。
    条も同じく、(幅÷条間) を切り捨てた数に 1 を足します。
    例: 長さ 10 m・株間 2.5 m なら 4 + 1 = 5 株です。株間が長さより大きい場合は株が 0 になるので ValueError です。
    """
    length = _to_pos_dec(length_m, "長さ")
    width = _to_pos_dec(width_m, "幅")
    spacing = _to_pos_dec(spacing_m, "株間")
    row_spacing = _to_pos_dec(row_spacing_m, "条間")
    result = _grid(length, width, spacing, row_spacing)
    # 苗の数は株数と同じ（余裕率は含めない）
    result["display"] = _display(result)
    return result


# {"責務":{"plant_count":"面積から正方形の圃場とみなし、格子状に植えられる株数と必要な苗の数を求める"},
#  "処理":["面積を正の数として検査する","一辺を面積の平方根で求める","plant_count_rect に一辺の長さと幅を渡して株数を求める"],
#  "引数":{"area_m2":"面積（m²、正の数。正方形とみなす）","spacing_m":"株間（m、正の数）","row_spacing_m":"条間（m、正の数）"},
#  "戻り値":{"count":"株数（int、切り捨て）","rows":"条数（int）","per_row":"1 条あたりの株数（int）","display":"株数と苗の数を書いた 1 行の表示文"},
#  "エラー":{"ValueError":"負・ゼロ・数でない・bool・有限でない値、または株間が一辺より大きい・条間が一辺より大きい場合"}}
def plant_count(area_m2, spacing_m, row_spacing_m):
    area = _to_pos_dec(area_m2, "面積")
    spacing = _to_pos_dec(spacing_m, "株間")
    row_spacing = _to_pos_dec(row_spacing_m, "条間")
    with localcontext() as ctx:
        ctx.prec = _PREC
        # 面積だけでは形が決まらないので、正方形の一辺を面積の平方根にする
        side = area.sqrt()
    return plant_count_rect(side, side, spacing, row_spacing)
