# 判断: 純粋関数。副作用なし。
# 補足: 行数は 3 桁区切りで「N 行」の表示にする。bool は int として扱わず TypeError とする。

# {"責務":"行数を「1,234 行」の表示文字列にする","処理":"型を確かめ、0 以上か確かめ、3 桁区切りの数字に「 行」を付ける","引数":{"count":"行数。0 以上の int（bool 不可）"},"戻り値":"「1,234 行」の形の str","エラー":"count が int でない（bool を含む）時は TypeError、0 未満の時は ValueError"}
def neo_data_line_count_text(count: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    if count < 0:
        raise ValueError("count は 0 以上で指定してください")

    # 3 桁区切りにして単位を付ける
    return f"{count:,} 行"
