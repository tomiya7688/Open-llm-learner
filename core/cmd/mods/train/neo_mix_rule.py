# 「ニューラル混合」の区間の並びについて、隣り合う区間の次元と形式が揃っているかを確かめる純粋な関数。標準ライブラリのみ。ファイル I/O やネットワークは使わない。
# 判断: 区間の番号は 1 から数える（人が読む問題文のため）
# 判断: 隣り合う区間は method の違いを問題にしない。dim と form だけを揃える規則にする
# 判断: dim は 1 以上の整数とし、0 以下は ValueError にする（次元として成り立たないため）
# 判断: method と form は空文字を不正とし ValueError にする
# 判断: 区間が 1 個だけの時は隣が無いので、問題は出さない

REQUIRED_KEYS = ("method", "dim", "form")


# {"責務":{"check_mix":"区間の列について、隣り合う区間の dim と form が一致するかを確かめる"},
#  "処理":["segments が list か確かめる","空の list を ValueError にする","各区間を検査する（dict・必須キー・型・値）","隣り合う区間の dim を比べ、違えば区間の番号付きの問題文を作る","隣り合う区間の form を比べ、違えば区間の番号付きの問題文を作る","問題が 1 つも無ければ ok を True にする"],
#  "引数":{"segments":"区間の辞書の list。各区間は method(str)、dim(int)、form(str) を持つ"},
#  "戻り値":{"ok":"問題が 1 つも無い時 True","problems":"問題文の list（無ければ空の list）"},
#  "副作用":"なし（引数の list と辞書は変えない）",
#  "エラー":{"TypeError":"segments が list でない、区間が dict でない、または値の型が違う時","ValueError":"segments が空、必須キーが欠けた、dim が 1 未満、method か form が空文字の時"},
#  "補足":["区間の番号は 1 から数える","method の違いは問題にしない","問題は見つけた順に list へ入れる"]}
def check_mix(segments):
    # segments が list か確かめる
    if not isinstance(segments, list):
        raise TypeError("segments は list で指定してください")
    # 区間が 0 個では混合の並びとして判定できないため止める
    if len(segments) == 0:
        raise ValueError("区間が 0 個です。1 個以上指定してください")

    # 判定の前に全区間を検査し、1 つでも不正なら途中の結果を返さずに止める
    for number, segment in enumerate(segments, start=1):
        _validate_segment(segment, number)

    problems = []
    # 隣り合う組（区間 i と区間 i+1）を順に比べる
    for i in range(1, len(segments)):
        left = segments[i - 1]
        right = segments[i]
        # 番号は人が読む値に合わせ、区間 i と区間 i+1 と書く
        if left["dim"] != right["dim"]:
            problems.append(
                "区間 {} と区間 {} で dim が違います（{} と {}）".format(
                    i, i + 1, left["dim"], right["dim"]
                )
            )
        if left["form"] != right["form"]:
            problems.append(
                "区間 {} と区間 {} で form が違います（{} と {}）".format(
                    i, i + 1, left["form"], right["form"]
                )
            )

    return {"ok": len(problems) == 0, "problems": problems}


# {"責務":{"_validate_segment":"1 つの区間が辞書で、必須キーと型・値の条件を満たすかを確かめる"},
#  "処理":["区間が dict か確かめる","必須キーが全て揃っているか確かめる","method・form が str、dim が int（bool を除く）か確かめる","method・form が空文字でなく、dim が 1 以上か確かめる"],
#  "引数":{"segment":"確かめる区間の辞書","number":"問題文に書く区間の番号（1 から数える）"},
#  "戻り値":"なし（不正な時は例外を投げる）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"区間が dict でない、または値の型が違う時","ValueError":"必須キーが欠けた、dim が 1 未満、method か form が空文字の時"},
#  "補足":["bool は int として扱わない"]}
def _validate_segment(segment, number):
    # 区間が dict でなければ、キーの有無を確かめられない
    if not isinstance(segment, dict):
        raise TypeError("区間 {} は dict で指定してください".format(number))

    # 欠けたキーをまとめて示し、綴りや作成ミスを見つけやすくする
    missing = [key for key in REQUIRED_KEYS if key not in segment]
    if missing:
        raise ValueError(
            "区間 {} に必須キーがありません: {}".format(number, ", ".join(missing))
        )

    method = segment["method"]
    dim = segment["dim"]
    form = segment["form"]
    # bool は int の一種だが、次元として意味が無いので型違いにする
    if not isinstance(method, str):
        raise TypeError("区間 {} の method は str で指定してください".format(number))
    if isinstance(dim, bool) or not isinstance(dim, int):
        raise TypeError("区間 {} の dim は int で指定してください".format(number))
    if not isinstance(form, str):
        raise TypeError("区間 {} の form は str で指定してください".format(number))

    # 値の範囲は型の確認の後に見る
    if method == "":
        raise ValueError("区間 {} の method が空文字です".format(number))
    if dim < 1:
        raise ValueError("区間 {} の dim は 1 以上にしてください".format(number))
    if form == "":
        raise ValueError("区間 {} の form が空文字です".format(number))
