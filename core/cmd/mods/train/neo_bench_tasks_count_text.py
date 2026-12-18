# 判断: 純粋関数。副作用なし。


# {"責務":"課題の数を表示用の文字列にする","処理":"型と範囲を確かめ、課題 N 件の形の文字列を作る","引数":{"count":"課題の数（int 0 以上）"},"戻り値":"課題 N 件の文字列","エラー":{"TypeError":"count が int でない（bool を含む）","ValueError":"count が負の数"}}
def neo_bench_tasks_count_text(count: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 件数は 0 以上である必要がある
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    return f"課題 {count} 件"
