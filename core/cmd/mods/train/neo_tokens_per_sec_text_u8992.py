# 判断: 純粋関数。副作用なし。
import math


# {"責務": "生成の速さを小数 1 桁の「トークン/秒」の表示にする", "処理": "tokens_per_sec を小数 1 桁に整形し「N.N トークン/秒」の形で返す", "引数": {"tokens_per_sec": "速さ（トークン毎秒）。0 以上の有限な int または float"}, "戻り値": "表示用の str（例: 12.3 トークン/秒）", "エラー": {"TypeError": "tokens_per_sec が int・float でない（bool を含む）", "ValueError": "tokens_per_sec が負、または有限でない"}}
def neo_tokens_per_sec_text_u8992(tokens_per_sec: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(tokens_per_sec, bool) or not isinstance(tokens_per_sec, (int, float)):
        raise TypeError("tokens_per_sec は数値で指定してください")
    # 値の範囲を確認する
    if not math.isfinite(tokens_per_sec):
        raise ValueError("tokens_per_sec は有限な値である必要があります")
    if tokens_per_sec < 0:
        raise ValueError("tokens_per_sec は 0 以上である必要があります")
    # 小数 1 桁の文字列に整形する
    return f"{tokens_per_sec:.1f} トークン/秒"
