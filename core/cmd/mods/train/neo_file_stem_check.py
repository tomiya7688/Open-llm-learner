# 判断: 拡張子は最後の「.」より後ろとする。先頭の「.」だけの名前（.bashrc など）は拡張子なしとみなし、名前をそのまま返す。


# {"責務": "ファイル名から拡張子を除いた基本部分を返す", "処理": "型と空文字、区切り文字を確認し、最後の「.」より前を返す。先頭の「.」だけの名前は拡張子なしとして名前をそのまま返す", "引数": {"name": "ファイル名（区切り文字を含まない str）"}, "戻り値": "拡張子を除いた基本部分の文字列", "エラー": {"TypeError": "name が str でない（bool を含む）", "ValueError": "name が空、または「/」「\\」を含む"}}
def file_stem_check(name: str) -> str:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 空の名前は基本部分が取れないため拒否する
    if name == "":
        raise ValueError("ファイル名が空です")
    # 区切り文字を含む名前はパスとみなして拒否する
    if "/" in name or "\\" in name:
        raise ValueError("ファイル名に区切り文字を含めることはできません")
    # 最後の「.」より前を基本部分とする（位置 0 の「.」は拡張子の区切りにしない）
    dot = name.rfind(".")
    if dot <= 0:
        return name
    return name[:dot]
