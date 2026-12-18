# 判断: 純粋関数。副作用なし。空の判定は空白のみの名前も空として ValueError にする。


# {"責務": "書き出しの名前と版から「名前-vN」の表示を作る", "処理": "名前が空でないことと版が 1 以上であることを確かめ、「名前-v版」を返す", "引数": {"name": "書き出しの名前。空でない str（空白のみは空とみなす）", "version": "版の番号。1 以上の int"}, "戻り値": "「名前-vN」の形の str", "エラー": {"TypeError": "name が str でない、または version が int でない（bool を含む）", "ValueError": "name が空（空白のみを含む）、または version が 1 未満"}}
def neo_export_name_version_text(name: str, version: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    if isinstance(version, bool) or not isinstance(version, int):
        raise TypeError("version は int で指定してください")
    # 値の範囲を確認する
    if name.strip() == "":
        raise ValueError("name は空でない必要があります")
    if version < 1:
        raise ValueError("version は 1 以上である必要があります")
    return f"{name}-v{version}"
