"""回覧板の回し順を求める純粋な関数。

外部へ通信せず、名前の一覧と開始の人を受け取って順番を返す。
"""


# 名前の一覧と開始の人を検査する内部関数
# {
#   "責務": {"_validate_members": "回覧の名前の一覧と開始の人を検査する"},
#   "処理": ["一覧が空でなく、名前が文字列であることを確かめる", "空の名前と重複を拒否する", "開始の人が一覧にあることを確かめる"],
#   "引数": {"members": "名前の一覧", "start": "開始の人の名前"},
#   "戻り値": {"members_list": "検査を通った名前の一覧（list）"},
#   "エラー": {"ValueError": "一覧・名前・開始の人が不正"},
#   "補足": ["同じ名前の人は二人として区別できないので、重複を拒否する"]
# }
def _validate_members(members, start):
    # 一覧は list または tuple であること
    if not isinstance(members, (list, tuple)):
        raise ValueError("members は名前の一覧である必要があります")
    if len(members) == 0:
        raise ValueError("members は一人以上である必要があります")

    # 各名前は空でない文字列であること
    for name in members:
        if not isinstance(name, str) or name.strip() == "":
            raise ValueError("members の名前は空でない文字列である必要があります")

    # 同じ名前が二つあると、回す順が決まらないので拒否する
    if len(set(members)) != len(members):
        raise ValueError("members に同じ名前が重複しています")

    # 開始の人は一覧の中にいること
    if not isinstance(start, str) or start not in members:
        raise ValueError("start は members の中の名前である必要があります")

    return list(members)


# 開始の人から始めて、全員が一回ずつ回る順番を返す
# {
#   "責務": {"circulation_plan": "回覧板を開始の人から始め、全員が一回ずつ回る順番を返す"},
#   "処理": ["名前の一覧と開始の人を検査する", "開始の人の位置を求める", "その位置から一覧を一周させる"],
#   "引数": {"members": "回覧に加わる人の名前の一覧（重複なし）", "start": "最初に回す人の名前（members の中の一人）"},
#   "戻り値": {"order": "回す順の名前の一覧（list、全員が一回ずつ入る）"},
#   "エラー": {"ValueError": "一覧が空・名前が不正・重複・開始の人が一覧にない"},
#   "補足": ["元の一覧は変更しない", "入力の順番を崩さずに、開始の人から一周させる"]
# }
def circulation_plan(members, start):
    # 入力を検査し、一覧を複製する
    names = _validate_members(members, start)

    # 開始の人の位置を求める
    position = names.index(start)

    # 開始の人から後ろへ一周させ、先頭に戻る前の部分を後ろに付ける
    return names[position:] + names[:position]
