# 判断: 名称は前後の空白を除いた結果が空なら空とみなす。型違いは TypeError、空は ValueError とする。


# {"責務": "利用条件の名称を日本語の一行ラベルにする", "処理": "名称が空でないことを確かめ、「利用条件: 名称」の形で返す", "引数": {"name": "利用条件の名称。空でない str"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "name が str でない", "ValueError": "name が空または空白のみ"}}
def neo_license_label_text_u8831(name: str) -> str:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 空の名称は表示できないので拒否する
    if name.strip() == "":
        raise ValueError("name は空でない必要があります")
    return f"利用条件: {name}"
