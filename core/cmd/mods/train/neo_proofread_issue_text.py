# 判断: 純粋関数。副作用なし。
# 指摘の件数を表示文に変える（U9068）。通信・保存は行わない。


# {"責務":"指摘の件数を表示文（指摘 N 件・指摘なし）に変換する","処理":"件数を 0 以上の整数として確かめ、0 なら「指摘なし」、1 以上なら「指摘 N 件」を作る","引数":"count: 指摘の件数（int、0 以上）","戻り値":"表示文の文字列","エラー":"int でない（bool を含む）時は TypeError、0 未満は ValueError"}
def neo_proofread_issue_text(count):
    # bool は int として扱わず、件数として拒否する
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    if count < 0:
        raise ValueError("count は 0 以上で指定してください")
    # 0 件は「指摘なし」と書き、件数の数字は出さない
    if count == 0:
        return "指摘なし"
    return "指摘 " + str(count) + " 件"
