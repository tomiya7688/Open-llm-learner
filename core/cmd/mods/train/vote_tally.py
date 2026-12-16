# 得票数の集計（U4407）。投票用紙に書かれた候補名の一覧と候補の名簿から、候補ごとの得票数と無効票の数を求める純粋な関数。
# 空欄と名簿にない名前は無効票として数える。外部には接続せず、標準ライブラリだけを使う。
# 不正な入力は ValueError で止め、値を推測で補わない。


# {"責務":"候補の名簿が、空でない文字列の重複のない一覧であることを確かめる",
#  "処理":["list か tuple であることを確かめる","各候補名が空でない str であることを確かめる","重複がないことを確かめる","list にして返す"],
#  "引数":{"roster":"候補の名簿"},
#  "戻り値":{"list[str]":"名簿の候補名の一覧（入力と同じ順）"},
#  "エラー":{"ValueError":"名簿が一覧でない、空の候補名がある、または重複がある場合"},
#  "副作用":{}}
def _check_roster(roster):
    if not isinstance(roster, (list, tuple)):
        raise ValueError("候補の名簿は list か tuple で指定してください")
    names = []
    for i, name in enumerate(roster):
        if not isinstance(name, str) or name.strip() == "":
            raise ValueError(f"名簿の {i} 番目の候補名 {name!r} は空でない文字列で指定してください")
        names.append(name)
    if len(set(names)) != len(names):
        raise ValueError("名簿に同じ候補名が重複しています")
    return names


# {"責務":"投票用紙の候補名の一覧から、候補ごとの得票数と無効票の数を求め、得票の多い順に並べる",
#  "処理":["投票用紙と名簿の形を確かめる","名簿の各候補の得票を 0 で初期化する","各投票用紙について、空欄なら無効票にする","名簿の候補名と完全に一致すれば、その候補の得票にする","それ以外は無効票にする","得票の多い順に並べる（同数は名簿の順）"],
#  "引数":{"ballots":"投票用紙に書かれた候補名の list か tuple（空欄は空文字）","roster":"候補の名簿"},
#  "戻り値":{"dict":"votes は候補ごとの {candidate, count} の list（得票の多い順）、invalid は無効票の数"},
#  "エラー":{"ValueError":"投票用紙が一覧でない、投票用紙が文字列でない、または名簿が不正な場合"},
#  "副作用":{},
#  "補足":"候補名は完全一致で比べ、空白や表記のゆれは補正しない"}
def tally_votes(ballots, roster):
    names = _check_roster(roster)
    if not isinstance(ballots, (list, tuple)):
        raise ValueError("投票用紙は list か tuple で指定してください")
    counts = {name: 0 for name in names}
    invalid = 0
    for i, ballot in enumerate(ballots):
        if not isinstance(ballot, str):
            raise ValueError(f"{i} 番目の投票用紙 {ballot!r} は文字列で指定してください")
        # 空欄（空白だけの場合を含む）は無効票
        if ballot.strip() == "":
            invalid += 1
        elif ballot in counts:
            counts[ballot] += 1
        else:
            # 名簿にない名前は無効票
            invalid += 1
    # sorted は安定なので、同数の候補は名簿の順のまま並ぶ
    ordered = sorted(names, key=lambda name: -counts[name])
    votes = [{"candidate": name, "count": counts[name]} for name in ordered]
    return {"votes": votes, "invalid": invalid}
