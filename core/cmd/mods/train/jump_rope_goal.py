# 縄跳びの目標回数（U5216）。今の一日の回数から目標の回数まで、日数で等しく増やす一日ごとの回数の一覧を求める。
# 外部への通信・ファイルの読み書きは行わない。
# 判断（仮）: 戻り値は「一日目から日数分の、その日の終わりの回数」の一覧で、最後の要素は必ず目標の回数になる。
# 判断（仮）: 目標の回数が今の回数より少ない時は ValueError にする（増やす計画の対象外）。
# 判断（仮）: 回数は整数に限り、bool と小数は拒否する。端数は前の日から一回ずつ足す（前の日に寄せる）。

# {"責務":{"_require_int":"整数で、下限以上の値かを確かめる"},
#  "処理":["bool と整数以外を拒否する","下限より小さい値を拒否する"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名","minimum":"許す最小の値"},
#  "戻り値":{"value":"確かめた整数"},
#  "エラー":"整数でない・下限未満の時は ValueError"}
def _require_int(value, name, minimum):
    # bool は整数の部分型だが、回数としては拒否する
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name}は整数で指定してください")
    if value < minimum:
        raise ValueError(f"{name}は {minimum} 以上で指定してください")
    return value


# {"責務":{"jump_rope_goal":"今の回数から目標の回数まで、日数で等しく増やす一日ごとの回数の一覧を求める"},
#  "処理":["今の回数・目標の回数・日数を整数として確かめる","目標の回数が今の回数より少ない時は拒否する","差を日数で割り、商を一日分の増え方、余りを前の日から一回ずつ足す","一日ごとの回数を累積して一覧にする"],
#  "引数":{"current":"今の一日の回数（回）、0 以上の整数","goal":"目標の回数（回）、今の回数以上の整数","days":"増やす日数、1 以上の整数"},
#  "戻り値":{"counts":"一日目から日数分の、その日の終わりの回数（回）の list。最後の要素は目標の回数"},
#  "エラー":"引数が整数でない・範囲外の時、目標が今の回数より少ない時は ValueError",
#  "補足":["日数が 1 の時は目標の回数だけの一覧になる"]}
def jump_rope_goal(current, goal, days):
    # 入力を整数として確かめる
    current = _require_int(current, "今の回数", 0)
    goal = _require_int(goal, "目標の回数", 0)
    days = _require_int(days, "日数", 1)
    # 減らす計画は対象外として拒否する
    if goal < current:
        raise ValueError("目標の回数は今の回数以上で指定してください")
    # 増やす総数を日数で割り、商を毎日の増え方にする
    diff = goal - current
    step, remainder = divmod(diff, days)
    counts = []
    total = current
    for day in range(1, days + 1):
        # 余りは前の日から一回ずつ足して、端数を前の日に寄せる
        total += step + (1 if day <= remainder else 0)
        counts.append(total)
    return counts


# {"責務":{"jump_rope_goal_text":"一日ごとの回数の一覧を、表示用の文字列の一覧にする"},
#  "処理":["一日ごとの回数を順に読み、「N日目 X回」の形の文字列にする"],
#  "引数":{"counts":"jump_rope_goal が返した回数の list"},
#  "戻り値":{"lines":"「N日目 X回」の形の文字列の list"},
#  "エラー":"特になし（一覧の中身は jump_rope_goal が作った整数を前提とする）",
#  "補足":["日本語の数字は使わず、日の番号は算用数字で書く"]}
def jump_rope_goal_text(counts):
    # 一日ごとに、日の番号と回数を並べる（日の番号は 1 から始まる）
    return [f"{day}日目 {count}回" for day, count in enumerate(counts, start=1)]
