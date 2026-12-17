# 判断: 表示は小数第1位で固定する。nan と inf は速度として意味がないため ValueError にする。
import math


# {"責務": "1 秒あたりのトークン数を「12.3 tok/s」の文字列にする", "処理": "型と有限性、符号を確認し、小数第1位の数値に単位を付けた文字列を作る", "引数": {"tokens_per_sec": "1 秒あたりのトークン数（0 以上の有限な int または float）"}, "戻り値": "例「12.3 tok/s」の文字列", "エラー": {"TypeError": "tokens_per_sec が int・float でない（bool を含む）", "ValueError": "tokens_per_sec が負、または nan・inf"}}
def token_rate_text(tokens_per_sec: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(tokens_per_sec, bool) or not isinstance(tokens_per_sec, (int, float)):
        raise TypeError("tokens_per_sec は数値で指定してください")
    # nan と inf は比較や表示が意味を持たないため拒否する
    if not math.isfinite(tokens_per_sec):
        raise ValueError("tokens_per_sec は有限な値である必要があります")
    # 負の速度は物理的に起こらないため拒否する
    if tokens_per_sec < 0:
        raise ValueError("tokens_per_sec は 0 以上である必要があります")
    return f"{tokens_per_sec:.1f} tok/s"
