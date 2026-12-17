# ジグソーパズルの残り（U5310）。全部のピース数と並べたピース数から、残りの数と完成の割合を求める。
# 外部への通信・ファイルの読み書きは行わない。
# {"責務":{"module":"全部と並べた数から、残りの数と完成の割合（パーセント）を求める"},
#  "処理":["_check_count: 整数（bool を除く）かを確かめる","jigsaw_remaining: 全部と並べた数の範囲を確かめ、残りと割合を求める"],
#  "補足":"判断: 完成の割合は小数第一位まで、四捨五入（半数は切り上げ側）で求める。表示は「残り N 枚・完成 P パーセント」の文字列にする。計算は Decimal で行う。"}

from decimal import Decimal, ROUND_HALF_UP


# 結果の単位（設計書の「枚」と「パーセント」）
UNIT_PIECES = "枚"
UNIT_PERCENT = "パーセント"


# {"責務":{"_check_count":"ピース数が bool を除く整数であることを確かめる"},
#  "処理":["bool を拒否する","int 以外を拒否する"],
#  "引数":{"value":"確かめるピース数","name":"エラー文に出す名前"},
#  "戻り値":{"int":"確かめたピース数（そのまま返す）"},
#  "エラー":"整数でない、または bool の時は ValueError"}
def _check_count(value, name):
    # bool は整数として扱わない
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(name + "は整数で指定してください")
    return value


# {"責務":{"jigsaw_remaining":"全部のピース数と並べた数から、残りの数と完成の割合を求めて返す"},
#  "処理":["全部が 1 以上か確かめる","並べた数が 0 以上で全部以下か確かめる","残り = 全部 − 並べた数を求める","完成の割合 = 並べた数 ÷ 全部 × 100 を小数第一位に四捨五入する"],
#  "引数":{"total_pieces":"全部のピース数（整数、1 以上）","placed_pieces":"並べたピース数（整数、0 以上で全部以下）"},
#  "戻り値":{"remaining":"残りの数（整数、枚）","percent":"完成の割合（小数第一位、パーセント）","text":"表示の文字列（例: 残り 5 枚・完成 33.3 パーセント）"},
#  "エラー":"全部が 1 未満、並べた数が範囲外、または整数でない時は ValueError"}
def jigsaw_remaining(total_pieces, placed_pieces):
    # 整数として確かめる
    total = _check_count(total_pieces, "全部のピース数")
    placed = _check_count(placed_pieces, "並べたピース数")

    # 全部は 1 以上とする
    if total < 1:
        raise ValueError("全部のピース数は 1 以上にしてください")

    # 並べた数は 0 以上で全部以下とする
    if placed < 0 or placed > total:
        raise ValueError("並べたピース数は 0 以上で全部以下にしてください")

    # 残りは全部から並べた数を引く
    remaining = total - placed

    # 完成の割合を小数第一位に四捨五入する（半数は切り上げ側）
    percent = (Decimal(placed) * 100 / Decimal(total)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)

    text = "残り " + str(remaining) + " " + UNIT_PIECES + "・完成 " + str(percent) + " " + UNIT_PERCENT
    return {"remaining": remaining, "percent": float(percent), "text": text}
