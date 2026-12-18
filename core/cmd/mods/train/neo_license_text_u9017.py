# 判断: 純粋関数。副作用なし。


# {"責務": "許諾の名前を表示用の一行にする", "処理": "name が空文字でないことを確かめ、「許諾: 名前」の形の文字列を返す", "引数": {"name": "許諾の名前（空でない str）"}, "戻り値": "「許諾: 名前」の形の文字列", "エラー": {"TypeError": "name が str でない", "ValueError": "name が空文字"}}
def neo_license_text_u9017(name: str) -> str:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 空文字は表示できないため拒否する
    if name == "":
        raise ValueError("name は空でない必要があります")
    return f"許諾: {name}"
