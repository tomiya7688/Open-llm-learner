# 画像サイズ（幅と高さ）の検査。学習や推論へ渡す前に、幅と高さが規則に合うかを確かめて、問題の説明文を日本語で返す。標準ライブラリだけで動く。
# {"責務":{"module":"画像の幅と高さが 1 以上・最大辺以下・指定の倍数かを検査し、問題のある項目を日本語で返す"},
#  "処理":["幅と高さが int（bool を除く）かを確かめる","max_side と multiple_of が 1 以上かを確かめる","幅と高さのそれぞれについて、1 以上・最大辺以下・倍数の順に検査する"],
#  "引数":{},"戻り値":{},"副作用":{},
#  "エラー":{"TypeError":"幅か高さが int でない時（bool を含む）","ValueError":"multiple_of か max_side が 1 未満の時"},
#  "補足":["問題が無い時は空のリストを返す","幅と高さが 1 未満のときは、最大辺と倍数の検査を省いて 1 以上の説明だけを返す"]}


# {"責務":{"_check_int":"値が int（bool を除く）であることを確かめる"},
#  "処理":["型を直接比べて bool を除く int かを確かめる"],
#  "引数":{"value":"検査する値","name":"エラー文に出す引数名"},
#  "戻り値":{"型":"None","値":"なし"},
#  "副作用":{},
#  "エラー":{"TypeError":"int でない時、または bool の時"},
#  "補足":["bool は int の一種なので isinstance では通さない"]}
def _check_int(value, name):
    # bool は int のサブクラスなので、型を直接比べて除く
    if type(value) is not int:
        raise TypeError("%s は int で指定してください: %r" % (name, value))


# {"責務":{"_dimension_issues":"一つの辺（幅または高さ）について、問題の説明文を並べる"},
#  "処理":["1 以上でなければ 1 以上の説明を返して終える","最大辺を超えていれば最大辺の説明を加える","倍数でなければ倍数の説明を加える"],
#  "引数":{"label":"「幅」または「高さ」","size":"検査する辺の長さ","max_side":"最大辺","multiple_of":"倍数の基準"},
#  "戻り値":{"型":"list[str]","値":"問題の説明文の列（問題が無ければ空）"},
#  "副作用":{},
#  "エラー":{},
#  "補足":["1 未満のときは他の検査を省く。0 以下の辺を倍数の判定へ回すと意味が崩れるため"]}
def _dimension_issues(label, size, max_side, multiple_of):
    # 0 以下は寸法として成り立たないので、この時点で説明して終える
    if size < 1:
        return ["%sは 1 以上にしてください" % label]
    issues = []
    # 最大辺を超える時は上限の説明を入れる
    if size > max_side:
        issues.append("%sは %d 以下にしてください" % (label, max_side))
    # 倍数でない時は、倍数の説明を入れる（上限超えと並んでも両方返す）
    if size % multiple_of != 0:
        issues.append("%sは %d の倍数にしてください" % (label, multiple_of))
    return issues


# {"責務":{"check_image_size":"画像の幅と高さを規則に照らして検査し、問題のある項目の日本語の説明文を返す"},
#  "処理":["幅と高さが int（bool を除く）かを確かめる","max_side と multiple_of が 1 以上かを確かめる","幅、高さの順に、辺ごとの説明文を集める"],
#  "引数":{"width":"画像の幅（ピクセル）","height":"画像の高さ（ピクセル）","max_side":"幅と高さの上限（既定 2048）","multiple_of":"幅と高さが満たすべき倍数（既定 8）"},
#  "戻り値":{"型":"list[str]","値":"問題のある項目の日本語の説明文。問題が無ければ空リスト"},
#  "副作用":{},
#  "エラー":{"TypeError":"width か height が int でない時（bool を含む）","ValueError":"multiple_of か max_side が 1 未満の時"},
#  "補足":["説明文は幅、高さの順に並ぶ","引数の検査は寸法の検査より先に行う"]}
def check_image_size(width: int, height: int, max_side: int = 2048, multiple_of: int = 8) -> list[str]:
    # 寸法は整数だけを受け付ける（bool も拒否する）
    _check_int(width, "width")
    _check_int(height, "height")
    _check_int(max_side, "max_side")
    _check_int(multiple_of, "multiple_of")
    # 検査の基準が 1 未満だと判定が成り立たないので、先に拒否する
    if multiple_of < 1:
        raise ValueError("multiple_of は 1 以上で指定してください: %d" % multiple_of)
    if max_side < 1:
        raise ValueError("max_side は 1 以上で指定してください: %d" % max_side)
    # 幅と高さの順に説明文を集める
    issues = _dimension_issues("幅", width, max_side, multiple_of)
    issues += _dimension_issues("高さ", height, max_side, multiple_of)
    return issues
