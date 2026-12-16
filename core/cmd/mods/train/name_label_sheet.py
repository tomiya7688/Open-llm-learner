# 名札の並び（U4214）。名前の一覧を一枚に入る枚数ごとに分け、空いた欄は空文字で埋める。
# 印刷用の並びを作るだけで、印刷や保存はしない。標準ライブラリだけを使い、外部へ通信しない。
# {"責務":{"module":"名前の一覧を一枚の枚数ごとのページに分け、空欄を埋める"},
#  "処理":["_check_names: 名前の一覧が空でない文字列だけか検査する","_check_per_page: 一枚の枚数が 1 以上の整数か検査する","label_sheet: 枚数ごとに切り分け、足りない欄を空文字で埋める"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}


# {"責務":{"_check_names":"名前の一覧の型と各要素を検査する"},
#  "処理":["一覧かを確かめる","各要素が空でない文字列かを確かめる"],
#  "引数":{"names":"検査する名前の一覧"},
#  "戻り値":"なし（問題があれば例外を出す）",
#  "エラー":{"ValueError":"一覧でない・文字列でない・空文字の要素がある場合"}}
def _check_names(names):
    # 一覧以外は並べられないので拒否する
    if not isinstance(names, (list, tuple)):
        raise ValueError("names は一覧で指定してください")
    for item in names:
        # 空の名札は意味がないので拒否する
        if not isinstance(item, str) or item == "":
            raise ValueError("names の要素は空でない文字列で指定してください")


# {"責務":{"_check_per_page":"一枚の枚数（bool を除く 1 以上の整数）を検査する"},
#  "処理":["bool を拒否する","int 以外を拒否する","1 未満を拒否する"],
#  "引数":{"per_page":"検査する一枚の枚数"},
#  "戻り値":"なし（問題があれば例外を出す）",
#  "エラー":{"ValueError":"整数でない・1 未満の場合"}}
def _check_per_page(per_page):
    # bool は int の一種だが、枚数としては意味がないので拒否する
    if isinstance(per_page, bool) or not isinstance(per_page, int):
        raise ValueError("per_page は整数で指定してください")
    if per_page < 1:
        raise ValueError("per_page は 1 以上で指定してください")


# {"責務":{"label_sheet":"名前の一覧を一枚ごとのページに分け、足りない欄を空文字で埋める"},
#  "処理":["names と per_page を検査する","per_page 件ずつ切り分けてページを作る","最後のページの空いた欄を空文字で埋める"],
#  "引数":{"names":"名札に書く名前の一覧（順番どおり）","per_page":"一枚の名札の枚数（1 以上の整数）"},
#  "戻り値":"ページごとの一覧（各ページは per_page 件、空欄は空文字）。名前が無ければ空の一覧",
#  "エラー":{"ValueError":"names・per_page の型や値が不正な場合"}}
def label_sheet(names, per_page):
    # 入力を先に全部検査する
    _check_names(names)
    _check_per_page(per_page)

    pages = []
    for start in range(0, len(names), per_page):
        # 最後のページだけ件数が足りないので、空文字で欄を埋める
        page = list(names[start:start + per_page])
        page.extend([""] * (per_page - len(page)))
        pages.append(page)
    return pages
