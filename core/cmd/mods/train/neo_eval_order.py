# Neo の評価の系列の名前を、基準を先頭にして並べ直す純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: 系列の名前が空（空白のみを含む）または重複する時は ValueError にする
# 判断: 基準の名前が系列に無い時は ValueError にする（基準の無い並べ替えは作らない）
# 判断: 基準以外の並びは、元の系列の順をそのまま保つ


# {"責務":{"order_series":"評価の系列の名前を、基準を先頭にして残りを元の順にした list にする"},
#  "処理":["names が list か確かめ、違えば TypeError にする","baseline が str か確かめ、違えば TypeError にする","各名前が str か確かめ、違えば TypeError にする","名前が空白のみ、または重複していれば ValueError にする","baseline が名前に無ければ ValueError にする","baseline を先頭にし、残りを元の順で続けて返す"],
#  "引数":{"names":"評価の系列の名前の list（各要素は str）","baseline":"先頭に置く基準の名前"},
#  "戻り値":{"ordered":"基準を先頭にした名前の list。元の系列と同じ要素を持つ"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"names が list でない、または要素や baseline が str でない時","ValueError":"名前が空または重複する時、baseline が names に無い時"},
#  "補足":["names を変更せず、新しい list を返す"]}
def order_series(names: list, baseline: str) -> list:
    # 系列と基準の型を確かめる
    if not isinstance(names, list):
        raise TypeError("names は list で指定してください")
    if not isinstance(baseline, str):
        raise TypeError("baseline は文字列で指定してください")

    # 名前の中身を確かめる（空と重複を弾く）
    seen = set()
    for name in names:
        if not isinstance(name, str):
            raise TypeError("系列の名前は文字列で指定してください: " + repr(name))
        if name.strip() == "":
            raise ValueError("空の系列名は使えません")
        if name in seen:
            raise ValueError("系列名が重複しています: " + name)
        seen.add(name)

    # 基準が系列に無ければ並べ替えられない
    if baseline not in seen:
        raise ValueError("基準の系列名が見つかりません: " + baseline)

    # 基準を先頭にし、残りは元の順を保つ
    rest = [name for name in names if name != baseline]
    return [baseline] + rest
