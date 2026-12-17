# 判断: 0 件も『データ 0 件』と表示する。負の件数は ValueError。桁区切りは常に 3 桁ごとの『,』にする
# データ件数を『データ 1,234 件』の形の文字列にする純粋関数の試験対象。外部への通信・ファイル操作は行わない。
# {"責務":{"module":"データ件数を3桁区切りの表示文字列にする"},
#  "処理":["引数が int（bool を除く）か確かめる","負の値を拒否する","3桁区切りの表示文字列に整える"],
#  "補足":"表示の言語や単位は固定の『データ』『件』を使う。"}


# {"責務":{"dataset_count_line":"データ件数を『データ 1,234 件』の形の文字列にする"},
#  "処理":["引数が int か確かめる（bool は拒否）","負の値を拒否する","3桁ごとに『,』を入れて文字列にする"],
#  "引数":{"count":"データの件数（int、0 以上）"},
#  "戻り値":{"str":"表示文字列（例: 『データ 1,234 件』）"},
#  "エラー":"負の値の時は ValueError。int でない時（bool を含む）は TypeError"}
def dataset_count_line(count: int) -> str:
    # bool は int の一種だが、件数としては扱わない
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    if count < 0:
        raise ValueError("count は 0 以上で指定してください")
    # 書式指定の『,』で 3 桁区切りにする
    return f"データ {count:,} 件"
