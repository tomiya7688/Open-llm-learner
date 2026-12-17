# TAH の微調整で、保存された層の配置と新しい層の配置の違いを求める純粋な関数。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: 層の一覧はリストまたはタプルで受け取り、文字列の配置（"MMMW"）は受け付けない（parse_pattern で一覧にしてから渡す）
# 判断: 層の文字は大文字の M・W・G だけを許し、それ以外は ValueError にする
# 判断: 層の数が違う時は、短い方の範囲で changed と keep を求め、長い方の余りは含めない
# 判断: 空の一覧は受け付け、違いは空になる

_LAYER_KINDS = ("M", "W", "G")


# {"責務":{"_check_layers":"層の一覧がリストまたはタプルで、各要素が M・W・G の文字か確かめる"},
#  "処理":["文字列なら ValueError にする（配置は一覧で渡す決まりのため）","リストかタプル以外は TypeError にする","各要素が M・W・G の文字か確かめる","確かめた一覧をリストにして返す"],
#  "引数":{"layers":"層の一覧","name":"エラー文に使う引数名"},
#  "戻り値":"層の文字のリスト",
#  "副作用":"なし",
#  "エラー":{"TypeError":"層の一覧がリストでもタプルでもなく、文字列でもない時","ValueError":"文字列で渡された時、または要素が M・W・G の文字でない時"}}
def _check_layers(layers, name):
    if isinstance(layers, str):
        raise ValueError(name + " は層の一覧で指定してください。文字列の配置は parse_pattern で一覧にしてから渡してください")
    if not isinstance(layers, (list, tuple)):
        raise TypeError(name + " は層の一覧（リストまたはタプル）で指定してください")

    for i, ch in enumerate(layers):
        if not isinstance(ch, str) or ch not in _LAYER_KINDS:
            raise ValueError(name + " の " + str(i) + " 番目は M・W・G のいずれかで指定してください")
    return list(layers)


# {"責務":{"diff_layers":"保存された層の配置と新しい層の配置を比べ、違う層と同じ層を示す"},
#  "処理":["両方の配置を _check_layers で確かめる","短い方の長さの範囲で、位置ごとに層を比べる","違う位置は changed（位置・元の層・新しい層）に入れる","同じ位置は keep に入れる","層の数が同じかを same_length に入れる"],
#  "引数":{"saved_pattern":"保存された層の配置（M・W・G の一覧）","new_pattern":"新しい層の配置（M・W・G の一覧）"},
#  "戻り値":{"same_length":"層の数が同じなら True","changed":"違う位置の一覧。各要素は index・from・to を持つ辞書","keep":"同じ位置の番号の一覧"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"配置が一覧でも文字列でもない時","ValueError":"文字列の配置が渡された時、または層の文字が M・W・G でない時"},
#  "補足":["番号は 0 始まり","層の数が違う時、長い方の余りは changed にも keep にも入らない"]}
def diff_layers(saved_pattern, new_pattern):
    saved = _check_layers(saved_pattern, "saved_pattern")
    new = _check_layers(new_pattern, "new_pattern")

    # 比べられる範囲は短い方の長さ
    common = min(len(saved), len(new))
    changed = []
    keep = []
    for i in range(common):
        if saved[i] == new[i]:
            keep.append(i)
        else:
            changed.append({"index": i, "from": saved[i], "to": new[i]})

    return {
        "same_length": len(saved) == len(new),
        "changed": changed,
        "keep": keep,
    }
