# 判断: 純粋関数。副作用なし。

# {"責務": "データの行数を表示用の文字列にする", "処理": "行数を 3 桁区切りにして「N 行」の形で返す", "引数": {"count": "行数（int、0 以上）"}, "戻り値": "「N 行」の形の str", "エラー": {"TypeError": "count が int でない（bool を含む）", "ValueError": "count が負"}}
def neo_dataset_line_count_text(count: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 負の行数は表示できないので拒否する
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    # 3 桁区切りで「N 行」にする
    return f"{count:,} 行"
