# 判断: 割合は int または float で 0.0 以上 1.0 以下を受け付ける。小数第1位以下は .5 を切り上げて整数にする。bool・文字列・None は TypeError、NaN・無限大・範囲外は ValueError とする。
import math


# 内部: 数値の型を確認する（bool は数値として扱わない）
def _check_number_type(value) -> None:
    # bool は int の一種だが、割合としては意味がないため拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("ratio は int または float で指定してください")


# 内部: 値が有限な数で、0.0 以上 1.0 以下かを確認する
def _check_range(value) -> None:
    # 無限大と NaN は大小比較の前に拒否する
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("ratio は有限な値である必要があります")
    # 割合の範囲は両端を含む 0.0 から 1.0
    if value < 0.0 or value > 1.0:
        raise ValueError("ratio は 0.0 以上 1.0 以下である必要があります")


# 内部: 小数第1位以下を .5 で切り上げる（組み込みの round は偶数丸めなので使わない）
def _round_half_up(value: float) -> int:
    # 割合は 0 以上なので、負の値の扱いは考えなくてよい
    return math.floor(value + 0.5)


# {"責務": "0.0〜1.0 の割合を「42%」の形の表示文字列にする", "処理": "型と範囲を検査し、100 倍して .5 を切り上げた整数に % を付ける", "引数": {"ratio": "割合。0.0 以上 1.0 以下の int または float（bool 不可）"}, "戻り値": "例: 42% の形の文字列", "エラー": {"TypeError": "ratio が数値でない、または bool である", "ValueError": "ratio が有限でない、または 0.0 未満・1.0 超過である"}}
def percent_text(ratio: float) -> str:
    # 型を先に確認し、次に範囲を確認する
    _check_number_type(ratio)
    _check_range(ratio)
    # 割合を百分率に直してから整数へ丸める
    percent = _round_half_up(ratio * 100)
    # 整数の後ろに % を付けるだけの表示にする
    # 例: 0.125 は 12.5 になり、切り上げて 13% となる
    return f"{percent}%"
