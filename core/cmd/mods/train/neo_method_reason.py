# Neo の手法の登録から、採用の可否と理由の一覧を作る純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: 手法の name が空（空白のみを含む）または重複する時は ValueError にする
# 判断: 不採用の手法で reason が空（空白のみを含む）の時は、理由の無い不採用として ValueError にする。採用の時は reason を表示しない
# 判断: 登録の要素に name・adopted・reason のどれかが無い時は ValueError にする


# {"責務":{"_check_entry":"登録の1要素の型と必須項目を確かめ、name・adopted・reason を取り出す"},
#  "処理":["要素が dict か確かめ、違えば TypeError にする","name・adopted・reason が揃っているか確かめ、無ければ ValueError にする","name が str か確かめ、空白のみなら ValueError にする","adopted が bool か確かめる（1 などの整数は受けない）","reason が str か確かめる","name・adopted・reason の順に返す"],
#  "引数":{"entry":"手法の登録の1要素（dict）"},
#  "戻り値":{"tuple":"(name, adopted, reason) の3つ組"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"要素が dict でない、または項目の型が違う時","ValueError":"必須項目が無い時、または name が空の時"},
#  "補足":["name の前後の空白は取らず、そのまま使う"]}
def _check_entry(entry):
    # 要素は dict でなければならない
    if not isinstance(entry, dict):
        raise TypeError("手法の登録の要素は dict で指定してください")

    # 3 つの項目が揃っているか確かめる
    for key in ("name", "adopted", "reason"):
        if key not in entry:
            raise ValueError("手法の登録に " + key + " がありません")

    name = entry["name"]
    adopted = entry["adopted"]
    reason = entry["reason"]

    # name は空でない文字列に限る
    if not isinstance(name, str):
        raise TypeError("name は文字列で指定してください")
    if name.strip() == "":
        raise ValueError("name は空にできません")

    # adopted は bool に限る
    if not isinstance(adopted, bool):
        raise TypeError("adopted は bool で指定してください")

    # reason は文字列に限る
    if not isinstance(reason, str):
        raise TypeError("reason は文字列で指定してください")

    return name, adopted, reason


# {"責務":{"method_reasons":"手法の登録から、採用の可否と理由の文字列の一覧を作る"},
#  "処理":["registry が list か確かめ、違えば TypeError にする","各要素を _check_entry で確かめる","name が重複していれば ValueError にする","採用なら「name: 採用」、不採用なら「name: 不採用（reason）」を作る","不採用で reason が空なら ValueError にする","登録の順を保って list にして返す"],
#  "引数":{"registry":"手法の登録の list。各要素は name（str）・adopted（bool）・reason（str）を持つ dict"},
#  "戻り値":{"lines":"「name: 採用」または「name: 不採用（reason）」の文字列の list。登録が空なら []"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"registry が list でない、または要素や項目の型が違う時","ValueError":"name が空または重複する時、必須項目が無い時、不採用で reason が空の時"},
#  "補足":["採用の手法は reason を表示しない"]}
def method_reasons(registry: list) -> list:
    # 登録全体は list でなければならない
    if not isinstance(registry, list):
        raise TypeError("registry は list で指定してください")

    lines = []
    seen = set()
    for entry in registry:
        name, adopted, reason = _check_entry(entry)

        # 同じ name が2回あると結果が一意にならないので弾く
        if name in seen:
            raise ValueError("手法の name が重複しています: " + name)
        seen.add(name)

        if adopted:
            lines.append(name + ": 採用")
        else:
            # 理由の無い不採用は記録しない
            if reason.strip() == "":
                raise ValueError("不採用の手法には理由が必要です: " + name)
            lines.append(name + ": 不採用（" + reason + "）")
    return lines
