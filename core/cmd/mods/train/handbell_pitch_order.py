# 曲の音の名前の列からハンドベルの番号の並びと、一度に鳴らす組を求める（U5014）。
# 外部への通信・保存は行わない。
# {"責務":{"module":"ハンドベルの音の列をベルに振り分け、一度に鳴らす組に分ける"},
#  "処理":["_check_notes: 音の列が七つの音名だけか確かめる","_find_bell: 同じ音のベルのうち、直前の番号と今の組に無いものを探す","handbell_pitch_order: 組ごとに同じベルを一度だけ使い、同じ音が続く時は別のベルに振る"],
#  "補足":"判断（設計書に無い値を仮に決めた）: 音名は C D E F G A B の七つ（半音は扱わない）。一組は最大八つの音とし、同じベルを一組に二度入れない。ベルが足りない時は新しいベルを作る。ベルの番号は一から振る。組は音の順番（0 始まり）の並びで返す。"}
# 一組に入れる音の数の上限（仮）
MAX_GROUP_SIZE = 8
# 扱う音名（半音は扱わない）
PITCHES = ("C", "D", "E", "F", "G", "A", "B")


# {"責務":{"_check_notes":"音の列がリストか組で、要素が音名の文字列だけか確かめ、不正なら拒否する"},
#  "処理":["リストか組か確かめる","各要素が文字列で PITCHES に含まれるか確かめる"],
#  "引数":{"notes":"確かめる音の列"},
#  "戻り値":{"notes":"確かめた音の列（リストに直したもの）"},
#  "エラー":"音の列でない、音名でない要素がある時は ValueError"}
def _check_notes(notes):
    if not isinstance(notes, (list, tuple)):
        raise ValueError("音の列はリストか組で指定してください")
    for pitch in notes:
        if not isinstance(pitch, str) or pitch not in PITCHES:
            raise ValueError("音名は C D E F G A B のいずれかで指定してください")
    return list(notes)


# {"責務":{"_find_bell":"同じ音のベルから、直前に使ったベルと今の組に既にあるベルを除いた最初の番号を探す"},
#  "処理":["同じ音のベルを番号の小さい順に見る","直前のベルと今の組のベルを除く","残った最初のベルを返す。無ければ None"],
#  "引数":{"bell_numbers":"同じ音のベルの番号の列","previous_bell":"直前の音に使ったベルの番号（無ければ None）","used_bells":"今の組で既に使ったベルの番号の集合"},
#  "戻り値":{"bell":"選んだベルの番号、無ければ None"},
#  "エラー":"なし"}
def _find_bell(bell_numbers, previous_bell, used_bells):
    for bell in bell_numbers:
        if bell != previous_bell and bell not in used_bells:
            return bell
    return None


# {"責務":{"handbell_pitch_order":"音の列をベルの番号の並びと、一度に鳴らす組に分けて返す"},
#  "処理":["音の列を検査する","音ごとに、同じ音の直前と同じ組に無いベルを選ぶ","組が八つになったら、または今の組に選べるベルが無い時は組を改める","選べるベルが無ければ新しいベルを作る"],
#  "引数":{"notes":"音名の列（C D E F G A B の文字列のリストか組）"},
#  "戻り値":{"ベルの番号":"音ごとに鳴らすベルの番号の列（一から振る整数）","組":"一度に鳴らす音の順番（0 始まり）の組の列","組の数":"組の数（単位は組）","ベルの数":"使うベルの数","ベルの音":"ベルの番号から音名への辞書"},
#  "エラー":"音の列でない、または音名でない要素がある時は ValueError"}
def handbell_pitch_order(notes):
    notes = _check_notes(notes)

    bells_by_pitch = {}   # 音名 → ベルの番号の列
    bell_pitch = {}       # ベルの番号 → 音名
    bell_numbers = []     # 音ごとのベルの番号
    groups = []           # 確定した組
    current_group = []    # 今の組の音の順番
    used_bells = set()    # 今の組で使ったベル
    previous_bell = None  # 直前の音のベル
    next_bell = 1

    for index, pitch in enumerate(notes):
        # 組が上限に達したら改める
        if len(current_group) >= MAX_GROUP_SIZE:
            groups.append(current_group)
            current_group, used_bells = [], set()

        chosen = _find_bell(bells_by_pitch.get(pitch, []), previous_bell, used_bells)

        # 同じ音のベルが今の組で使い切られていれば、組を改めて選び直す
        if chosen is None and bells_by_pitch.get(pitch) and current_group:
            groups.append(current_group)
            current_group, used_bells = [], set()
            chosen = _find_bell(bells_by_pitch[pitch], previous_bell, used_bells)

        # 選べるベルが無ければ新しいベルを作る
        if chosen is None:
            chosen = next_bell
            next_bell += 1
            bells_by_pitch.setdefault(pitch, []).append(chosen)
            bell_pitch[chosen] = pitch

        current_group.append(index)
        used_bells.add(chosen)
        bell_numbers.append(chosen)
        previous_bell = chosen

    if current_group:
        groups.append(current_group)

    return {
        "ベルの番号": bell_numbers,
        "組": groups,
        "組の数": len(groups),
        "ベルの数": next_bell - 1,
        "ベルの音": bell_pitch,
    }
