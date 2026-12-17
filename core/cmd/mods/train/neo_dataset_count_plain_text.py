# 判断: 件数は 0 件も「0 件」と表示する。負は ValueError、型違い（bool を含む）は TypeError とする。
# 注記: 既存の neo_dataset_count_text.py は「データ 1,234 件」の形のため、仕様の「1,234 件」の形は別名のこのモジュールに実装する。


# {"責務": "データ件数を「1,234 件」の 3 桁区切りの文字列にする", "処理": "型と範囲を確かめ、3 桁ごとに「,」を入れて「件」を付ける", "引数": {"count": "データ件数（int、0 以上）"}, "戻り値": "表示用の文字列（例: 1,234 件）", "エラー": {"TypeError": "count が int でない（bool を含む）", "ValueError": "count が負"}}
def neo_dataset_count_text(count: int) -> str:
    # bool は int の一種だが件数としては扱わない
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    # 書式指定の「,」で 3 桁区切りにする
    return f"{count:,} 件"
