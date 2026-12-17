# 判断: 待機の割合は 0〜100 の int に限る。範囲外は四捨五入や丸めで直さず ValueError にする。bool は数値として扱わず TypeError にする。表示は整数のまま「待機 N%」とし、小数の割合は受け付けない。


# 待機の割合として許容する最小値と最大値（両端を含む）
_MIN_PERCENT = 0
_MAX_PERCENT = 100


# {"責務": "待機の割合の型と範囲を検査する", "処理": "bool と int 以外は TypeError にする。0〜100 の外側は ValueError にする", "引数": {"value": "検査する割合。int を想定する"}, "戻り値": "なし", "エラー": {"TypeError": "int でない（bool を含む）", "ValueError": "0 未満、または 100 を超える"}}
def _check_percent(value) -> None:
    # bool は int の一種だが、割合としては扱わないため先に弾く
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("idle_percent は int で指定してください")
    # 範囲外は表示を作らず、値の誤りとして知らせる
    if value < _MIN_PERCENT or value > _MAX_PERCENT:
        raise ValueError(
            f"idle_percent は {_MIN_PERCENT} 以上 {_MAX_PERCENT} 以下で指定してください"
        )


# {"責務": "待機の割合を日本語の一行にする", "処理": "int の割合を検査し、整数のまま「待機 N%」の形で返す", "引数": {"idle_percent": "待機の割合（%）。0〜100 の int"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "int でない（bool を含む）", "ValueError": "0 未満、または 100 を超える"}}
def idle_percent_line(idle_percent: int) -> str:
    # 先に検査し、不正な値では表示文字列を作らない
    _check_percent(idle_percent)
    # 整数のまま表示するため、丸めや小数の処理は行わない
    # 百分率の記号は全角の文字列を使わず、半角の % を付ける
    return f"待機 {idle_percent}%"
