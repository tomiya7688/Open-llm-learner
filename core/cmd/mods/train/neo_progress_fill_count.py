# 判断: 埋める数は整数の切り捨て（// の整数除算）で求める。割合 0〜100・幅 1〜80 の範囲外は ValueError とする。


# {"責務": "進捗の割合と幅から、塗りつぶす文字数を求める", "処理": "percent に width を掛けて 100 で整数除算し、小数を切り捨てた値を返す", "引数": {"percent": "割合（int、0〜100）", "width": "表示幅（int、1〜80）"}, "戻り値": "埋める数（int）", "エラー": {"TypeError": "percent または width が int でない（bool を含む）", "ValueError": "percent が 0〜100 の範囲外、または width が 1〜80 の範囲外"}}
def neo_progress_fill_count(percent: int, width: int) -> int:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(percent, bool) or not isinstance(percent, int):
        raise TypeError("percent は int で指定してください")
    if isinstance(width, bool) or not isinstance(width, int):
        raise TypeError("width は int で指定してください")
    # 値の範囲を確認する
    if percent < 0 or percent > 100:
        raise ValueError("percent は 0 以上 100 以下である必要があります")
    if width < 1 or width > 80:
        raise ValueError("width は 1 以上 80 以下である必要があります")
    # 整数除算で小数を切り捨てる
    return percent * width // 100
