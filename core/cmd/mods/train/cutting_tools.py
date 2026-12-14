# 板材の取り数の計算（U2313）。板の長さ・幅と部材の長さ・幅、刃の幅（kerf）から、縦横の並べ方の両方で取れる個数を求め、多い方を選ぶ。
# 部材ごとの必要数から、必要な板の枚数を概算する（余りの配置の最適化はしない）。
# 計算は Decimal で行う。標準ライブラリだけを使う。
# {"責務":{"module":"板材から部材を取る個数と、部材の必要数に対する板の枚数の概算を行う"},
#  "処理":["_to_dec: 数値を検査して Decimal にする","_to_pos: 0 より大きい値を受ける","_to_kerf: 0 以上の刃の幅を受ける","_used: n 個並べた時に使う長さ（刃の幅を含む）を求める","_fit: 長さに入る最大の個数を求める","cut_yield: 縦横の並べ方の個数を比べ、多い方を返す","cut_plan: 部材ごとの板の枚数を概算して合計する"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
from decimal import ROUND_FLOOR, Decimal, InvalidOperation


# {"責務":{"_to_dec":"数値を検査して Decimal にする"},
#  "処理":["bool は数として扱わない","float は repr の文字列から作る（二進の誤差を避ける）","有限でない値を拒否する"],
#  "引数":{"value":"int・float・Decimal・数を表す文字列","name":"エラー文に出す項目名"},
#  "戻り値":"有限の Decimal",
#  "エラー":{"ValueError":"数でない・bool・有限でない（inf や nan）場合"}}
def _to_dec(value, name):
    # bool は int の一種だが、寸法としては意味がないので拒否する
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
    # inf・nan は計算に使えないので拒否する
    if not d.is_finite():
        raise ValueError(f"{name} は有限の数で指定してください")
    return d


# {"責務":{"_to_pos":"0 より大きい寸法を Decimal にする"},
#  "処理":["_to_dec で数として検査する","0 以下を拒否する"],
#  "引数":{"value":"数として扱える値","name":"エラー文に出す項目名"},
#  "戻り値":"0 より大きい有限の Decimal",
#  "エラー":{"ValueError":"数でない・bool・有限でない・0 以下の場合"}}
def _to_pos(value, name):
    d = _to_dec(value, name)
    # 寸法は正の数でなければ取り数が定まらない
    if d <= 0:
        raise ValueError(f"{name} は 0 より大きい値で指定してください")
    return d


# {"責務":{"_to_kerf":"刃の幅を 0 以上の Decimal にする"},
#  "処理":["_to_dec で数として検査する","負の値を拒否する"],
#  "引数":{"value":"数として扱える値（刃の幅）","name":"エラー文に出す項目名"},
#  "戻り値":"0 以上の有限の Decimal",
#  "エラー":{"ValueError":"数でない・bool・有限でない・負の値の場合"}}
def _to_kerf(value, name):
    d = _to_dec(value, name)
    # 刃の幅は 0 を含むが、負にはならない
    if d < 0:
        raise ValueError(f"{name} は 0 以上で指定してください")
    return d


# {"責務":{"_used":"n 個を並べた時に使う長さを求める"},
#  "処理":["0 個なら 0 を返す","1 個以上なら、部材の長さ n 本と、その間の刃の幅 n-1 回分を足す"],
#  "引数":{"n":"並べる個数（0 以上の整数）","size":"部材の寸法（0 より大きい Decimal）","kerf":"刃の幅（0 以上の Decimal）"},
#  "戻り値":"使う長さの Decimal",
#  "エラー":{}}
def _used(n, size, kerf):
    if n <= 0:
        return Decimal(0)
    return n * size + (n - 1) * kerf


# {"責務":{"_fit":"板の寸法に入る最大の個数を求める"},
#  "処理":["割り算で目安の個数を出す","目安を前後に動かし、使う長さが板の寸法を超えない最大の個数に合わせる"],
#  "引数":{"board":"板の寸法（0 より大きい Decimal）","size":"部材の寸法（0 より大きい Decimal）","kerf":"刃の幅（0 以上の Decimal）"},
#  "戻り値":"入る最大の個数（0 以上の int）。部材が板より大きい場合は 0",
#  "エラー":{}}
def _fit(board, size, kerf):
    # 割り算の誤差で個数がずれないように、目安を使う長さで確かめ直す
    n = int(((board + kerf) / (size + kerf)).to_integral_value(rounding=ROUND_FLOOR))
    while _used(n + 1, size, kerf) <= board:
        n += 1
    while n > 0 and _used(n, size, kerf) > board:
        n -= 1
    return n


# {"責務":{"cut_yield":"板から部材を取る個数を、縦横の並べ方で比べて多い方を返す"},
#  "処理":["寸法を検査する（寸法は 0 より大きく、刃の幅は 0 以上）","縦は部材の長さを板の長さ方向、部材の幅を板の幅方向に並べる","横は部材を 90 度回し、部材の長さを板の幅方向に並べる","両方の個数を求め、多い方を選ぶ（同じ時は縦）","残りは板の寸法から、選んだ並べ方で使う長さを引いた値にする（個数が 0 の時は板の寸法のまま）"],
#  "引数":{"board_length":"板の長さ（0 より大きい）","board_width":"板の幅（0 より大きい）","part_length":"部材の長さ（0 より大きい）","part_width":"部材の幅（0 より大きい）","kerf":"刃の幅（0 以上）"},
#  "戻り値":{"count":"取れる個数（int）","layout":"\"縦\" または \"横\"","remain_length":"長さ方向の残り（Decimal、0 以上）","remain_width":"幅方向の残り（Decimal、0 以上）","display":"日本語の1行の表示文"},
#  "エラー":{"ValueError":"寸法が数でない・0 以下・刃の幅が負の場合"}}
def cut_yield(board_length, board_width, part_length, part_width, kerf):
    bl = _to_pos(board_length, "板の長さ")
    bw = _to_pos(board_width, "板の幅")
    pl = _to_pos(part_length, "部材の長さ")
    pw = _to_pos(part_width, "部材の幅")
    k = _to_kerf(kerf, "刃の幅")

    # 縦: 部材の長さを板の長さ方向に並べる
    n_len_tate = _fit(bl, pl, k)
    n_wid_tate = _fit(bw, pw, k)
    count_tate = n_len_tate * n_wid_tate

    # 横: 部材を 90 度回し、部材の幅を板の長さ方向に並べる
    n_len_yoko = _fit(bl, pw, k)
    n_wid_yoko = _fit(bw, pl, k)
    count_yoko = n_len_yoko * n_wid_yoko

    # 個数が多い方を選ぶ。同じ時は縦を選ぶ
    if count_yoko > count_tate:
        layout, count, n_len, n_wid, size_len, size_wid = "横", count_yoko, n_len_yoko, n_wid_yoko, pw, pl
    else:
        layout, count, n_len, n_wid, size_len, size_wid = "縦", count_tate, n_len_tate, n_wid_tate, pl, pw

    # 1 個も取れない時は板が余すので、残りは板の寸法のままにする
    if count == 0:
        remain_length, remain_width = bl, bw
    else:
        remain_length = bl - _used(n_len, size_len, k)
        remain_width = bw - _used(n_wid, size_wid, k)

    display = (
        f"板 {bl:f} × {bw:f} から部材 {pl:f} × {pw:f} を"
        f"{layout}の並べ方で {count} 個取れ、残りは {remain_length:f} × {remain_width:f} です"
    )
    return {
        "count": count,
        "layout": layout,
        "remain_length": remain_length,
        "remain_width": remain_width,
        "display": display,
    }


# {"責務":{"cut_plan":"部材ごとの必要数を満たす板の枚数を概算する"},
#  "処理":["板と刃の幅を検査する","部材ごとに cut_yield で最大の個数を求める","必要数を最大個数で割り、切り上げた枚数を部材の板の枚数にする","部材の枚数を合計する","余りの配置の最適化はしていない旨を display に入れる"],
#  "引数":{"board_length":"板の長さ（0 より大きい）","board_width":"板の幅（0 より大きい）","parts":"[{\"name\": 文字列, \"length\": 数, \"width\": 数, \"qty\": 0 以上の整数}] のリスト","kerf":"刃の幅（0 以上）"},
#  "戻り値":{"total_boards":"板の枚数の合計（int）","items":"部材ごとの [{\"name\", \"count_per_board\", \"layout\", \"qty\", \"boards\"}]","display":"概算である旨を含む日本語の1行の表示文"},
#  "エラー":{"ValueError":"parts が一覧でない・項目が足りない・数量が不正・寸法が不正・部材が板より大きくて必要数がある場合"}}
def cut_plan(board_length, board_width, parts, kerf):
    bl = _to_pos(board_length, "板の長さ")
    bw = _to_pos(board_width, "板の幅")
    k = _to_kerf(kerf, "刃の幅")
    if not isinstance(parts, (list, tuple)):
        raise ValueError("parts は部材の一覧で指定してください")

    items = []
    total = 0
    for index, part in enumerate(parts):
        if not isinstance(part, dict):
            raise ValueError(f"parts[{index}] は辞書で指定してください")
        for key in ("name", "length", "width", "qty"):
            if key not in part:
                raise ValueError(f"parts[{index}] に {key} がありません")
        name = str(part["name"])
        qty = part["qty"]
        # 数量は 0 以上の整数だけを受ける（bool や小数は拒否する）
        if isinstance(qty, bool) or not isinstance(qty, int) or qty < 0:
            raise ValueError(f"{name} の数量は 0 以上の整数で指定してください")

        # 寸法の検査を兼ねて、板から取れる最大の個数を求める
        yielded = cut_yield(bl, bw, part["length"], part["width"], k)
        count_per_board = yielded["count"]
        if qty > 0 and count_per_board == 0:
            raise ValueError(f"部材 {name} は板より大きく、板から取れません")

        # 必要数を最大個数で割って切り上げ、この部材専用の板の枚数とする
        boards = 0 if qty == 0 else (qty + count_per_board - 1) // count_per_board
        total += boards
        items.append({
            "name": name,
            "count_per_board": count_per_board,
            "layout": yielded["layout"],
            "qty": qty,
            "boards": boards,
        })

    display = (
        f"概算です。部材ごとに板を分けて計算し、余りの配置の最適化はしていません。"
        f"必要な板は合計 {total} 枚です"
    )
    return {"total_boards": total, "items": items, "display": display}
