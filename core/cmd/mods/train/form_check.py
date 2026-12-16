# 申込書の空欄確認（U4215）。項目と値の組、必須の項目から、必須なのに空欄の項目名を返す。
# 項目は申込書の記入順の組の一覧で受け取る。空欄は None か空白だけの文字列とする。
# 必須の項目が申込書に無い場合は推測せず拒否する。標準ライブラリだけを使い、外部へ通信しない。
# {"責務":{"module":"申込書の必須項目のうち空欄のものを、記入順に返す"},
#  "処理":["_check_form: 項目の組の形式と項目名の重複を検査する","_is_blank: 値が空欄かを判定する","missing_fields: 必須項目が申込書にあるか確かめ、空欄の必須項目を記入順に返す"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}


# {"責務":{"_check_form":"申込書の [項目名, 値] の組の一覧を検査し、項目名の一覧を返す"},
#  "処理":["一覧かを確かめる","各組が二要素で、項目名が空でない文字列かを確かめる","値が None か文字列かを確かめる","項目名の重複を拒否する"],
#  "引数":{"form":"[項目名, 値] の組の一覧（記入順）"},
#  "戻り値":"項目名の一覧（記入順）",
#  "エラー":{"ValueError":"一覧でない・組の形式が違う・値の型が違う・項目名が重複する場合"}}
def _check_form(form):
    # 申込書の型を先に確かめる
    if not isinstance(form, (list, tuple)):
        raise ValueError("form は [項目名, 値] の一覧で指定してください")

    names = []
    for item in form:
        if not isinstance(item, (list, tuple)) or len(item) != 2:
            raise ValueError("form の要素は [項目名, 値] の組で指定してください")
        name, value = item
        if not isinstance(name, str) or name == "":
            raise ValueError("項目名は空でない文字列で指定してください")
        # 値は未記入（None）か文字列だけ受け付ける
        if value is not None and not isinstance(value, str):
            raise ValueError("値は文字列か None で指定してください")
        names.append(name)

    # 同じ項目名が二つあると、どの値を見るか決められないので拒否する
    if len(set(names)) != len(names):
        raise ValueError("項目名が重複しています")
    return names


# {"責務":{"_is_blank":"値が空欄（None または空白だけ）かを判定する"},
#  "処理":["None なら空欄とする","文字列の前後の空白を除き、空なら空欄とする"],
#  "引数":{"value":"判定する値（None または文字列）"},
#  "戻り値":"空欄なら True",
#  "エラー":{}}
def _is_blank(value):
    # None は未記入、空白だけの文字列も未記入として扱う
    return value is None or value.strip() == ""


# {"責務":{"missing_fields":"必須の項目のうち、申込書で空欄になっているものを記入順に返す"},
#  "処理":["form を検査し、項目名の一覧を得る","required の各項目が申込書にあるか確かめる","記入順に並べ、必須で空欄の項目名だけを残す"],
#  "引数":{"form":"[項目名, 値] の組の一覧（記入順）","required":"必須の項目名の一覧"},
#  "戻り値":"必須で空欄の項目名の一覧（申込書の記入順）",
#  "エラー":{"ValueError":"form・required の型が不正な場合、または必須の項目が申込書に無い場合"}}
def missing_fields(form, required):
    # 申込書と必須項目の型を先に確かめる
    names = _check_form(form)
    if not isinstance(required, (list, tuple)):
        raise ValueError("required は一覧で指定してください")
    for item in required:
        if not isinstance(item, str):
            raise ValueError("required の要素は文字列で指定してください")
        # 申込書に無い項目は空欄かどうか判断できないので拒否する
        if item not in names:
            raise ValueError(f"必須の項目 {item} が申込書にありません")

    required_set = set(required)
    missing = []
    for name, value in form:
        if name in required_set and _is_blank(value):
            missing.append(name)
    return missing
