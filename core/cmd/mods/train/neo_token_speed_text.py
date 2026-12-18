# 判断: 毎秒の値は小数第 2 位以下を .5 切り上げで小数 1 桁にする（組み込みの round は偶数丸めのため使わない）。
# 丸めは整数の演算で行い、表示の桁を確定させる。bool と非数値、範囲外は拒否する。
import math


# {"責務": "生成したトークン数と経過秒から毎秒のトークン数を日本語の一行にする", "処理": "tokens ÷ seconds を小数 1 桁に四捨五入（.5 切り上げ）し「毎秒 N.N トークン」の形で返す", "引数": {"tokens": "生成したトークン数。0 以上の int", "seconds": "経過秒。0 より大きい有限な数"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "tokens が int でない、または seconds が数値でない（bool を含む）", "ValueError": "tokens が負、または seconds が 0 以下か有限でない"}}
def neo_token_speed_text(tokens: int, seconds: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(tokens, bool) or not isinstance(tokens, int):
        raise TypeError("tokens は int で指定してください")
    if isinstance(seconds, bool) or not isinstance(seconds, (int, float)):
        raise TypeError("seconds は数値で指定してください")
    # 値の範囲を確認する
    if tokens < 0:
        raise ValueError("tokens は 0 以上である必要があります")
    if not math.isfinite(seconds) or seconds <= 0:
        raise ValueError("seconds は 0 より大きい有限な値である必要があります")
    # 毎秒の値を 10 倍して .5 切り上げで整数にし、小数 1 桁の表示に組み立てる
    tenths = math.floor(tokens / seconds * 10 + 0.5)
    return f"毎秒 {tenths // 10}.{tenths % 10} トークン"
