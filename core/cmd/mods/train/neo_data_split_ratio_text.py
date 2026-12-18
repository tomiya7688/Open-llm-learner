# 判断: 純粋関数。副作用なし。


# {"責務":"学習と検証の割合を「学習 N% / 検証 M%」の表示にする","処理":"ratio が float か、0.0 より大きく 1.0 未満かを確かめ、学習の割合を百分率に丸めて残りを検証の割合にする。両方が 1 以上 99 以下になるよう丸める","引数":{"ratio":"学習の割合（float）"},"戻り値":"「学習 N% / 検証 M%」の str","副作用":"なし","エラー":{"TypeError":"ratio が float でない","ValueError":"ratio が 0.0 以下、1.0 以上、または NaN"}}
def neo_data_split_ratio_text(ratio):
    # 型を先に確認する
    if not isinstance(ratio, float):
        raise TypeError("ratio は float で指定してください")
    # 範囲外（NaN を含む）はエラーにする
    if not (0.0 < ratio < 1.0):
        raise ValueError("ratio は 0.0 より大きく 1.0 未満にしてください")
    # 百分率に丸め、表示で 0% が出ないよう 1 以上 99 以下に収める
    train = min(max(round(ratio * 100), 1), 99)
    return f"学習 {train}% / 検証 {100 - train}%"
