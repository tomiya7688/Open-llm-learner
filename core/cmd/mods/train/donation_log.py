"""寄付・会費を名前ごとに合計する純粋な関数。

名前と金額の組を受け取り、名前ごとの合計を名前の順に返す。
"""


# 名前と金額の一覧を検査する内部関数
# {
#   "責務": {"_validate_rows": "名前と金額の組の一覧を検査する"},
#   "処理": ["一覧が list か tuple かを確かめる", "各組が (名前, 金額) の二要素かを確かめる", "名前を空でない文字列として確かめる", "金額を bool を除く 0 以上の整数として確かめる"],
#   "引数": {"rows": "(名前, 金額) の組の一覧"},
#   "戻り値": {"checked": "検査を通った (名前, 金額) の組の list"},
#   "エラー": {"ValueError": "一覧・組・名前・金額が不正"},
#   "補足": ["金額は円の整数だけを受け付け、小数や文字列は推測で変換しない"]
# }
def _validate_rows(rows):
    # 一覧は list または tuple であること
    if not isinstance(rows, (list, tuple)):
        raise ValueError("rows は (名前, 金額) の組の一覧である必要があります")

    checked = []
    for row in rows:
        # 組は二要素の list または tuple であること
        if not isinstance(row, (list, tuple)) or len(row) != 2:
            raise ValueError("rows の各要素は (名前, 金額) の組である必要があります")
        name, amount = row
        # 名前は空でない文字列であること
        if not isinstance(name, str) or name.strip() == "":
            raise ValueError("名前は空でない文字列である必要があります")
        # 金額は bool を除く 0 以上の整数であること
        if isinstance(amount, bool) or not isinstance(amount, int):
            raise ValueError("金額は整数である必要があります")
        if amount < 0:
            raise ValueError("金額は 0 以上である必要があります")
        checked.append((name, amount))
    return checked


# 名前ごとの寄付・会費の合計を名前の順に返す
# {
#   "責務": {"donation_totals": "名前ごとに金額を合計し、名前の順に返す"},
#   "処理": ["名前と金額の一覧を検査する", "名前ごとに金額を足し合わせる", "名前の昇順に並べて (名前, 合計) の list にする"],
#   "引数": {"rows": "(名前, 金額) の組の一覧（金額は 0 以上の整数）"},
#   "戻り値": {"totals": "名前の昇順の (名前, 合計) の list（同じ名前は一件にまとめる）"},
#   "エラー": {"ValueError": "一覧・組・名前・金額が不正"},
#   "補足": ["空の一覧は空の list を返す", "元の一覧は変更しない"]
# }
def donation_totals(rows):
    # 入力を検査する
    checked = _validate_rows(rows)

    # 名前ごとに金額を足し合わせる
    totals = {}
    for name, amount in checked:
        totals[name] = totals.get(name, 0) + amount

    # 名前の順に並べて返す
    return sorted(totals.items(), key=lambda pair: pair[0])
