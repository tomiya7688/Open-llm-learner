# Neo の学習を、枠（時間などで区切った歩数）に分けて進める予定を作る純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: runs は枠と同じ長さの配列にする。残りが 0 になった後の枠は 0 を入れる
# 判断: checkpoints の番号は枠の番号ではなく、累計の歩数（1 始まり）とする。実際に進んだ歩数の範囲で checkpoint_every の倍数を昇順に入れる
# 判断: 枠の合計が steps_total に届かない時は、届いた分までを進めたとみなし、done は False にする
# 判断: steps_total が 0 なら、どの枠も 0 歩、checkpoints は空、done は True とする
# 判断: steps_per_window が空の時は、steps_total が 0 なら done True、1 以上なら done False とする

# {"責務":{"_check_int":"整数の引数の型と最小値を確かめる"},
#  "処理":["bool を含めて int か確かめ、違えば TypeError にする","最小値より小さければ ValueError にする"],
#  "引数":{"name":"エラー文に出す引数名","value":"確かめる値","minimum":"許される最小値"},
#  "戻り値":"なし（不正な時は例外を投げる）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"value が int でない時（bool を含む）","ValueError":"value が minimum より小さい時"},
#  "補足":["step_schedule の引数の確認に使う"]}
def _check_int(name: str, value, minimum: int) -> None:
    # bool は int の一種だが、歩数や間隔としては不正なので除く
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(name + " は整数で指定してください")
    if value < minimum:
        raise ValueError(name + " は " + str(minimum) + " 以上で指定してください")


# {"責務":{"step_schedule":"学習の合計歩数を枠に順に割り当て、各枠の歩数・チェックポイント・完了の有無を返す"},
#  "処理":["steps_total と checkpoint_every の型と値を確かめる","steps_per_window がリストか、中身が 0 以上の int か確かめる","残りの歩数を用意し、枠ごとに min(残り, 枠の歩数) を runs に入れて残りを減らす","実際に進んだ累計の歩数を求める","累計の歩数の範囲で checkpoint_every の倍数を昇順に checkpoints に入れる","残りが 0 なら done を True にして返す"],
#  "引数":{"steps_total":"学習の合計歩数（0 以上の整数）","steps_per_window":"枠ごとの歩数（0 以上の整数の配列）","checkpoint_every":"何歩ごとに保存するか（1 以上の整数）"},
#  "戻り値":{"runs":"枠ごとに実際に進める歩数の配列（枠と同じ長さ）","checkpoints":"保存する累計の歩数（1 始まり、昇順）","done":"合計歩数に届いたか（bool）"},
#  "副作用":"なし（引数の配列は変えない）",
#  "エラー":{"TypeError":"配列でない時、または値が int でない時（bool を含む）","ValueError":"steps_total が負、checkpoint_every が 0 以下、枠の歩数が負の時"},
#  "補足":["steps_per_window が空の時は runs が空になる","枠の歩数の合計が steps_total より多い時は、後ろの枠は 0 歩になる"]}
def step_schedule(steps_total: int, steps_per_window: list, checkpoint_every: int) -> dict:
    # 引数の型と値を確かめる
    _check_int("steps_total", steps_total, 0)
    _check_int("checkpoint_every", checkpoint_every, 1)
    if not isinstance(steps_per_window, list):
        raise TypeError("steps_per_window はリストで指定してください")
    for position, size in enumerate(steps_per_window):
        _check_int("steps_per_window[" + str(position) + "]", size, 0)

    # 残りの歩数。枠ごとに減らす
    remaining = steps_total
    runs = []
    for size in steps_per_window:
        # その枠で進める歩数は、残りと枠の歩数のうち小さい方
        run = min(remaining, size)
        runs.append(run)
        remaining -= run

    # 実際に進んだ累計の歩数
    executed = steps_total - remaining

    # 進んだ範囲で、checkpoint_every の倍数を昇順に並べる
    checkpoints = list(range(checkpoint_every, executed + 1, checkpoint_every))

    return {"runs": runs, "checkpoints": checkpoints, "done": remaining == 0}
