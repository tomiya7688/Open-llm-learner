# 判断: 割合は Decimal で計算し、小数第 1 位を四捨五入（.5 は切り上げ）する。総数は 1 以上、正解数は 0 以上で、正解数が総数を超えたら ValueError にする。
from decimal import Decimal, ROUND_HALF_UP


# {"責務": "正解数と総数から正答率の表示文字列を作る", "処理": "正解数を総数で割って百分率にし、小数第 1 位へ四捨五入して「正答率 NN.N%」にする", "引数": {"correct": "正解数。0 以上の int（bool 不可）", "total": "総数。1 以上の int（bool 不可）"}, "戻り値": "「正答率 NN.N%」の形の文字列", "エラー": {"TypeError": "correct または total が int でない（bool を含む）", "ValueError": "correct が負、total が 1 未満、または correct が total を超える"}}
def accuracy_percent_text_u8429(correct: int, total: int) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(correct, bool) or not isinstance(correct, int):
        raise TypeError("correct は int で指定してください")
    if isinstance(total, bool) or not isinstance(total, int):
        raise TypeError("total は int で指定してください")
    # 値の範囲を確認する
    if correct < 0:
        raise ValueError("correct は 0 以上である必要があります")
    if total < 1:
        raise ValueError("total は 1 以上である必要があります")
    if correct > total:
        raise ValueError("correct は total 以下である必要があります")
    # 10 進数のまま百分率を求め、小数第 1 位を切り上げ寄りの四捨五入で丸める
    percent = (Decimal(correct) * 100 / Decimal(total)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    return f"正答率 {percent}%"
