# 判断: 純粋関数。副作用なし。


# {"責務": "データの約束（contract）の版を表示用の一行にする", "処理": "version を「データ約束 vN」の形の文字列にする", "引数": {"version": "約束の版。1 以上の int"}, "戻り値": "表示用の一行文字列（例: データ約束 v3）", "エラー": {"TypeError": "version が int でない（bool を含む）", "ValueError": "version が 0 以下"}}
def neo_dataset_contract_version_text(version: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(version, bool) or not isinstance(version, int):
        raise TypeError("version は int で指定してください")
    # 版は 1 以上のみ有効とする
    if version < 1:
        raise ValueError("version は 1 以上である必要があります")
    return f"データ約束 v{version}"
