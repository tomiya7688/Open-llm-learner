# 判断: 純粋関数。副作用なし。
# 空の行の割合を整数の百分率にして「空 N%」の表示文字列にする（U9345）。
# 外部への通信・時刻の取得・保存は行わない。


# {"責務":"空の行の割合を「空 N%」の表示文字列にする","処理":["empty と total が int（bool を除く）かを確かめる","empty が負、total が 1 未満、または empty が total を超えたら ValueError にする","empty * 100 / total を整数に四捨五入する（0.5 は切り上げ）","「空 N%」を返す"],"引数":{"empty":"空の行の数（int、0 以上）","total":"全行数（int、1 以上）"},"戻り値":"表示用の文字列","エラー":"int でない時（bool を含む）は TypeError、範囲外の時は ValueError"}
def neo_data_empty_ratio_text(empty, total):
    # bool は int の一種だが、行数としては扱わず拒否する
    if isinstance(empty, bool) or not isinstance(empty, int):
        raise TypeError("空の行の数は int で指定してください")
    if isinstance(total, bool) or not isinstance(total, int):
        raise TypeError("全行数は int で指定してください")
    if empty < 0:
        raise ValueError("空の行の数は 0 以上で指定してください")
    if total < 1:
        raise ValueError("全行数は 1 以上で指定してください")
    if empty > total:
        raise ValueError("空の行の数は全行数以下で指定してください")
    # 浮動小数点を使わず、0.5 以上を切り上げる整数の四捨五入にする
    percent = (empty * 100 * 2 + total) // (2 * total)
    return f"空 {percent}%"
