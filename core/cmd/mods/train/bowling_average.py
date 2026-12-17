# ボウリングの平均点（U5422）。一ゲームごとの得点の一覧から、平均点を求める。
# 外部への通信・ファイルの読み書きは行わない。
# 判断: 得点は 0 以上 300 以下の整数（bool を除く）とする。平均点は Decimal で小数第一位に四捨五入（ROUND_HALF_UP）し、浮動小数点の誤差を避ける。

from decimal import Decimal, ROUND_HALF_UP


# {"責務":{"_check_score":"一ゲームの得点が整数で、0 以上 300 以下かを確かめる"},
#  "処理":["bool を含む整数以外を拒否する","0 未満または 300 を超える値を拒否する"],
#  "引数":{"score":"一ゲームの得点"},
#  "エラー":"整数でない、または範囲外の時は ValueError"}
def _check_score(score):
    if isinstance(score, bool) or not isinstance(score, int):
        raise ValueError("得点は整数で指定してください")
    if score < 0 or score > 300:
        raise ValueError("得点は 0 以上 300 以下で指定してください")


# {"責務":{"bowling_average":"得点の一覧から、小数第一位に四捨五入した平均点を求める"},
#  "処理":["得点の一覧（リストかタプル）であることを確かめる","空の一覧は拒否する","各得点を _check_score で確かめる","平均点 = 得点の合計 ÷ 件数を Decimal で小数第一位に四捨五入する","単位（点）と表示の文を添える"],
#  "引数":{"scores":"一ゲームごとの得点の一覧（各要素は 0 以上 300 以下の整数）"},
#  "戻り値":{"average":"平均点（点、小数第一位まで）","unit":"単位（点）","text":"表示の文"},
#  "エラー":"一覧でない、空、または得点が整数でない・範囲外の時は ValueError"}
def bowling_average(scores):
    if not isinstance(scores, (list, tuple)):
        raise ValueError("得点は一ゲームごとの得点のリストで指定してください")
    if len(scores) == 0:
        raise ValueError("得点が一件もありません")
    for score in scores:
        _check_score(score)
    # 合計と件数を Decimal にして割り、小数第一位で四捨五入する
    average = (Decimal(sum(scores)) / Decimal(len(scores))).quantize(
        Decimal("0.1"), rounding=ROUND_HALF_UP
    )
    return {"average": float(average), "unit": "点", "text": f"平均点は {average} 点です"}
