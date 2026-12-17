# 判断: 空文字は ValueError（名前が無いと結果も決まらないため）。拡張子を持てない名前（.bashrc・..x・...）は全体を返す。name. のように末尾が . の名前は、最後の . を区切りとして除く。str 以外は TypeError。


# {"責務": "ファイル名から最後の拡張子を除いた名前を返す", "処理": "最後の . の位置を探し、先頭の . だけの名前や、区切りより前がすべて . の名前は拡張子なしとして全体を返す", "引数": {"name": "ファイル名（パスの / は含まない前提）"}, "戻り値": "拡張子を除いた名前。拡張子が無い時は元の名前全体", "エラー": {"TypeError": "name が str でない", "ValueError": "name が空文字"}}
def filename_stem(name: str) -> str:
    # 型を先に確認する。bytes の . と比べて誤判定しないため
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 空のファイル名は、どこで切るかも何を返すかも決められないので拒否する
    if name == "":
        raise ValueError("name は空にできません")
    # 最後の . を探す。見つからない（-1）時は拡張子が無い
    idx = name.rfind(".")
    # 位置 0 の . だけは隠しファイルの印（.bashrc）であり、拡張子の区切りではない
    if idx <= 0:
        return name
    stem = name[:idx]
    # 区切りより前がすべて . の名前（..x や ...）は、拡張子ではなく名前の一部として全体を返す
    # strip(".") で空になるかどうかで判定する
    if stem.strip(".") == "":
        return name
    # ここまで来れば最後の . が拡張子の区切りなので、その前までを返す
    return stem
