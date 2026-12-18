# 判断: 小数 1 桁への丸めは四捨五入（.5 は切り上げ）とし、10 進の文字列から計算して浮動小数点の誤差を避ける。型違い（bool を含む）は TypeError、負または有限でない値は ValueError とする。
import math
from decimal import Context, Decimal, ROUND_HALF_UP


# {"責務": "データの平均の長さを表示用の一行にする", "処理": "平均のトークン数を小数 1 桁に四捨五入し、「平均 N.N トークン」の形で返す", "引数": {"mean_tokens": "平均の長さ（トークン）。0 以上の有限な float（int も可、bool は不可）"}, "戻り値": "表示用の一行文字列（例: 平均 12.5 トークン）", "エラー": {"TypeError": "mean_tokens が数値でない（bool を含む）", "ValueError": "mean_tokens が負または有限でない"}}
def neo_dataset_token_mean_text(mean_tokens: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(mean_tokens, bool) or not isinstance(mean_tokens, (int, float)):
        raise TypeError("mean_tokens は数値で指定してください")
    # 値の範囲を確認する
    if isinstance(mean_tokens, float) and not math.isfinite(mean_tokens):
        raise ValueError("mean_tokens は有限な値である必要があります")
    if mean_tokens < 0:
        raise ValueError("mean_tokens は 0 以上である必要があります")
    # 10 進の文字列から小数 1 桁を四捨五入する（桁数は十分に確保する）
    mean = Decimal(str(mean_tokens)).quantize(
        Decimal("0.1"), rounding=ROUND_HALF_UP, context=Context(prec=400)
    )
    return f"平均 {mean} トークン"
