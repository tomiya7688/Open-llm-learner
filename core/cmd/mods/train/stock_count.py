# 棚卸しの数の差を出す（U4417）。品目ごとの帳簿の数と実数から、差がある品目と差の数を求める。
# 帳簿に無い品目と、実数の無い品目は ValueError にする。差は「実数 − 帳簿」で表す。標準ライブラリだけを使う。
# {"責務":{"module":"帳簿と実数の差がある品目と、その数を求める"},
#  "処理":["_to_count: 0 以上の整数か検査する","_check_name: 品目名が空でない文字列か検査する","count_difference: 品目の対応を確かめ、差がある品目を返す"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}


# {"責務":{"_to_count":"0 以上の整数か検査する"},
#  "処理":["bool を除外する","整数でなければ ValueError にする","負の値なら ValueError にする"],
#  "引数":{"value":"検査する値","name":"エラー文に出す項目名"},
#  "戻り値":{"int":"検査済みの値"},
#  "副作用":{"ファイル":"なし","ネットワーク":"なし"},
#  "エラー":{"ValueError":"整数でない時、負の時"}}
def _to_count(value, name):
    # bool は int の下位型なので、先に除外する
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} は整数で指定してください")
    if value < 0:
        raise ValueError(f"{name} は 0 以上にしてください")
    return value


# {"責務":{"_check_name":"品目名が空でない文字列か検査する"},
#  "処理":["文字列でなければ ValueError にする","空の文字列なら ValueError にする"],
#  "引数":{"name":"検査する品目名"},
#  "戻り値":{"str":"検査済みの品目名"},
#  "副作用":{"ファイル":"なし","ネットワーク":"なし"},
#  "エラー":{"ValueError":"文字列でない時、空の時"}}
def _check_name(name):
    if not isinstance(name, str) or name == "":
        raise ValueError("品目名は空でない文字列で指定してください")
    return name


# {"責務":{"count_difference":"帳簿と実数の差がある品目と、その数を求める"},
#  "処理":["帳簿と実数が辞書か検査する","品目の対応が一致するか確かめ、無い品目は ValueError にする","品目ごとに実数から帳簿を引き、0 でない差だけを残す"],
#  "引数":{"book":"品目名から帳簿の数への辞書","actual":"品目名から実数への辞書"},
#  "戻り値":{"tuple":"(差の辞書, 差がある品目の数) の組。差は実数から帳簿を引いた値"},
#  "副作用":{"ファイル":"なし","ネットワーク":"なし"},
#  "エラー":{"ValueError":"辞書でない時、数や品目名が不正な時、品目の対応が一致しない時"}}
def count_difference(book, actual):
    if not isinstance(book, dict) or not isinstance(actual, dict):
        raise ValueError("帳簿と実数は辞書で指定してください")
    # 帳簿の数と品目名を検査する
    for name, count in book.items():
        _check_name(name)
        _to_count(count, "帳簿の数")
    # 実数側の品目が帳簿に無ければ拒否する
    for name, count in actual.items():
        _check_name(name)
        _to_count(count, "実数")
        if name not in book:
            raise ValueError(f"帳簿に無い品目です: {name}")
    # 実数の無い帳簿の品目は推測せず拒否する
    for name in book:
        if name not in actual:
            raise ValueError(f"実数が指定されていない品目です: {name}")
    # 差が 0 でない品目だけを残す
    differences = {}
    for name in book:
        diff = actual[name] - book[name]
        if diff != 0:
            differences[name] = diff
    return differences, len(differences)
