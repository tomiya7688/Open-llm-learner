# 判断: 純粋関数。副作用なし。


# {"責務":"ラベルの種類の数を表示用の文字列にする","処理":"int 型と範囲を確認し、0 なら「ラベルなし」、1 以上なら「ラベル N 種」を返す","引数":{"count":"ラベルの種類（int、0 以上）"},"戻り値":"表示用の文字列（str）","エラー":{"TypeError":"count が int でない（bool を含む）","ValueError":"count が 0 未満"}}
def neo_data_label_count_text(count: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 値の範囲を確認する
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    # 0 のときはラベルが無いことを示す
    if count == 0:
        return "ラベルなし"
    return f"ラベル {count} 種"
