# 判断: 純粋関数。副作用なし。
# 進めた後の版を「版 N」の形で返す。


# {"責務": "版を 1 つ進めて「版 N」の表示用文字列にする", "処理": "version が 1 以上の int であることを確かめ、version に 1 を足した値を「版 N」の形にする", "引数": {"version": "現在の版（int、1 以上）"}, "戻り値": "「版 N」の文字列（N は進めた後の版）", "エラー": {"TypeError": "version が int でない（bool を含む）", "ValueError": "version が 1 未満"}}
def neo_model_version_bump_text_u9023(version: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(version, bool) or not isinstance(version, int):
        raise TypeError("version は int で指定してください")
    # 範囲を確認する
    if version < 1:
        raise ValueError("version は 1 以上である必要があります")
    # 1 つ進めて表示する
    return f"版 {version + 1}"
