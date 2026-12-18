# 判断: 純粋関数。副作用なし。
# 吹き出しの幅（40〜100 の整数、%）を「幅 N%」の表示文字列にする（U9217）。外部への通信・保存は行わない。
# {"責務":"吹き出しの幅を「幅 N%」の表示文字列にする","処理":"幅の型を検査し、40 以上 100 以下なら「幅 N%」を返す。範囲外は ValueError","引数":"value は吹き出しの幅（int、%）","戻り値":"「幅 N%」の形の str","エラー":"value が int でない（bool を含む）時は TypeError。40 未満か 100 を超える時は ValueError"}
def neo_chat_bubble_width_text(value: int) -> str:
    # bool は int の部分類なので、先に除外して型違いとして拒否する
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("value は int で指定してください")
    # 範囲外は表示できないので ValueError にする
    if not (40 <= value <= 100):
        raise ValueError("幅は 40 から 100 の範囲で指定してください")
    return f"幅 {value}%"
