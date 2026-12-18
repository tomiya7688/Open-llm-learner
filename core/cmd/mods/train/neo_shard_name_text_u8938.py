# 判断: 純粋関数。副作用なし。桁数は 4 桁を下限とし、超える場合は桁のまま表示する。
# {"責務": "分割ファイルの名前を part-NNNN-of-MMMM の形にする", "処理": "分割番号と全体数を 4 桁ゼロ埋めで並べ、part-番号-of-全体の形の文字列にする", "引数": {"index": "分割番号。0 以上の int（bool は不可）", "total": "全体数。1 以上の int（bool は不可）"}, "戻り値": "分割ファイル名の文字列", "エラー": {"TypeError": "index または total が int でない、または bool", "ValueError": "index が 0 未満、total が 1 未満、または index が total 以上"}}
def shard_name_text(index: int, total: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(index, bool) or not isinstance(index, int):
        raise TypeError("index は int で指定してください")
    if isinstance(total, bool) or not isinstance(total, int):
        raise TypeError("total は int で指定してください")
    # 値の範囲を確認する
    if index < 0:
        raise ValueError("index は 0 以上である必要があります")
    if total < 1:
        raise ValueError("total は 1 以上である必要があります")
    if index >= total:
        raise ValueError("index は total 未満である必要があります")
    # 4 桁ゼロ埋めで組み立てる
    return f"part-{index:04d}-of-{total:04d}"
