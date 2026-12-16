# 行事の出欠の未回答（U4306）。名簿と回答者の一覧から、まだ回答していない名前を名簿の順に返す純粋な関数。
# ファイルや外部には触れず、標準ライブラリだけを使う。入力が文字列の一覧でない時は ValueError で止める。


# {"責務":"名簿と回答者の一覧を検査し、どちらも名前（文字列）の list であることを確かめる",
#  "処理":["名簿が list か tuple であることを確かめる","回答者が list か tuple であることを確かめる","各要素が文字列であることを確かめる","名簿に同じ名前が二度あれば止める"],
#  "引数":{"roster":"名簿の名前の列","responders":"回答者の名前の列"},
#  "戻り値":{"None":"検査が通った時は何も返さない"},
#  "エラー":{"ValueError":"list か tuple でない、名前が文字列でない、名簿に重複がある場合"},
#  "副作用":{}}
def _check_names(roster, responders):
    if not isinstance(roster, (list, tuple)):
        raise ValueError("名簿は list か tuple で指定してください")
    if not isinstance(responders, (list, tuple)):
        raise ValueError("回答者の一覧は list か tuple で指定してください")
    for name in roster:
        if not isinstance(name, str):
            raise ValueError("名簿の名前は文字列で指定してください")
    for name in responders:
        if not isinstance(name, str):
            raise ValueError("回答者の名前は文字列で指定してください")
    # 名簿に同じ名前が二つあると未回答かどうかを一意に決められないので止める
    if len(set(roster)) != len(roster):
        raise ValueError("名簿に同じ名前が重複しています")


# {"責務":"名簿のうち、回答者の一覧に無い名前（未回答）だけを名簿の順に返す",
#  "処理":["入力の形を検査する","回答者を集合にして、名簿の各名前が含まれるか調べる","含まれない名前だけを名簿の順に list にする"],
#  "引数":{"roster":"名簿の名前の列（重複不可）","responders":"回答済みの名前の列"},
#  "戻り値":{"list":"未回答の名前だけを名簿の順に並べた list。全員回答済みなら空の list"},
#  "エラー":{"ValueError":"入力の形が不正な場合（_check_names を参照）"},
#  "副作用":{}}
def pending_rsvp(roster, responders):
    _check_names(roster, responders)
    # 回答者は検索だけに使うので集合にする。回答者に名簿に無い名前があっても無視する
    answered = set(responders)
    return [name for name in roster if name not in answered]
