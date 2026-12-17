# 判断: 1 トークン当たりのバイトは 10 進数で割り、小数第1位の .5 を切り上げて表示する。トークン数 0 と負のバイト数は ValueError、型違い（bool を含む）は TypeError とする。
from decimal import Decimal, ROUND_HALF_UP


# {"責務": "バイト数とトークン数から 1 トークン当たりのバイト数を文字列にする", "処理": "num_bytes を num_tokens で割り、小数第1位で四捨五入して「4.2 バイト/トークン」の形で返す", "引数": {"num_bytes": "バイト数。0 以上の int（bool は不可）", "num_tokens": "トークン数。1 以上の int（bool は不可）"}, "戻り値": "例 「4.2 バイト/トークン」の文字列", "エラー": {"TypeError": "どちらかが int でない（bool を含む）", "ValueError": "num_tokens が 0 以下、または num_bytes が負"}, "補足": "Decimal で割って誤差を避ける"}
def neo_bytes_per_token_text(num_bytes: int, num_tokens: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(num_bytes, bool) or not isinstance(num_bytes, int):
        raise TypeError("num_bytes は int で指定してください")
    if isinstance(num_tokens, bool) or not isinstance(num_tokens, int):
        raise TypeError("num_tokens は int で指定してください")
    # 値の範囲を確認する（0 除算を防ぐ）
    if num_tokens <= 0:
        raise ValueError("num_tokens は 1 以上である必要があります")
    if num_bytes < 0:
        raise ValueError("num_bytes は 0 以上である必要があります")
    # 小数第1位で .5 を切り上げて表示する
    ratio = (Decimal(num_bytes) / Decimal(num_tokens)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    return f"{ratio} バイト/トークン"
