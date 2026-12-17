# 判断: 毎秒トークン数は 0 以上の有限な int または float のみ有効とする。負の値と nan・inf は ValueError、bool と数値以外は TypeError にする。
# 小数 1 桁の丸めは .5 を切り上げる（組み込みの round は偶数丸めのため使わない）。
import decimal
import math


# {"責務": "毎秒のトークン数を「毎秒 12.3 トークン」の表示文にする", "処理": "型と範囲を検査し、小数 1 桁に四捨五入して表示文を組み立てる", "引数": {"tokens_per_sec": "毎秒のトークン数（int または float、0 以上の有限値）"}, "戻り値": "「毎秒 〇.〇 トークン」の形式の str", "エラー": {"TypeError": "数値でない場合（bool を含む）", "ValueError": "負の値、nan、inf の場合"}}
def tokens_per_sec_text(tokens_per_sec: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(tokens_per_sec, bool) or not isinstance(tokens_per_sec, (int, float)):
        raise TypeError("tokens_per_sec は int か float で指定してください")
    # nan と inf は大小比較も表示もできないので、範囲の確認より前に弾く
    if isinstance(tokens_per_sec, float) and not math.isfinite(tokens_per_sec):
        raise ValueError("tokens_per_sec は有限な値である必要があります")
    if tokens_per_sec < 0:
        raise ValueError("tokens_per_sec は 0 以上である必要があります")
    # 文字列経由で十進数にすると、0.25 のような値を二進の誤差なしに .5 切り上げできる
    # 大きな値を量子化で桁落ちさせないよう、整数部の桁数に余裕を足して精度を決める
    prec = len(str(int(tokens_per_sec))) + 5
    ctx = decimal.Context(prec=prec, rounding=decimal.ROUND_HALF_UP)
    rounded = decimal.Decimal(str(tokens_per_sec)).quantize(decimal.Decimal("0.1"), context=ctx)
    # 指数表記（1E+2 など）を避け、固定小数点の表記で出す
    return f"毎秒 {format(rounded, 'f')} トークン"
