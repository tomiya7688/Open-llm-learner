# 層の連番シャードの読み込み順の計画（U4907）。
# 設計上の判断（設計書に値が無いため仮に決める）:
#  - 先読みは 1 件までとする。計算中のシャードと先読み中のシャードの 2 件が同時に常駐する上限になる。
#  - 手順は (操作, 番号) の組の列とし、操作は read（同期読み込み）・prefetch（先読み開始）・
#    compute（層の計算）・await（先読みの完了待ち）・release（参照を外して解放）の 5 種類とする。
#  - 番号は 1 つずつ 1 増える連続した列だけを受け付ける。連続しなければ ValueError とする。
#  - 空の列は空の手順（[]）を返す。


# {"責務":{"_check_numbers":"番号の列が整数（bool を除く）で、1 ずつ増える連続した列かを検査する"},
#  "引数":{"numbers":"シャードの番号の列"},
#  "戻り値":{"型":"なし"},"エラー":{"ValueError":"整数でない、負の値がある、連続していない場合"}}
def _check_numbers(numbers):
    previous = None
    for n in numbers:
        if isinstance(n, bool) or not isinstance(n, int) or n < 0:
            raise ValueError("シャードの番号は 0 以上の整数である必要があります")
        if previous is not None and n != previous + 1:
            raise ValueError(f"シャードの番号が連続していません: {previous} の次が {n}")
        previous = n


# {"責務":{"plan_stream_read":"番号の順に、先読みを 1 件まで使って読み・計算・解放する手順を作る"},
#  "処理":["番号の列を検査する","先頭の番号を同期読み込みする","各番号について、次の番号があれば先読みを開始する","現在の番号を計算し、参照を解放する","次の番号があれば先読みの完了を待つ"],
#  "引数":{"numbers":"シャードの番号の列（0 以上の整数で、1 ずつ増える連続した列）"},
#  "戻り値":{"型":"list","要素":"(操作, 番号) の組。操作は read・prefetch・compute・release・await のいずれか"},
#  "副作用":{"ファイル":"なし","外部接続":"なし","GPU":"なし"},
#  "エラー":{"ValueError":"numbers が list・tuple でない、番号が整数でない、連続していない場合"}}
def plan_stream_read(numbers):
    if not isinstance(numbers, (list, tuple)):
        raise ValueError("numbers は list または tuple である必要があります")
    _check_numbers(numbers)
    if len(numbers) == 0:
        return []

    steps = [("read", numbers[0])]
    last = len(numbers) - 1
    for i, n in enumerate(numbers):
        has_next = i < last
        if has_next:
            # 先読みは 1 件まで。次のシャードだけを読み始める
            steps.append(("prefetch", numbers[i + 1]))
        steps.append(("compute", n))
        steps.append(("release", n))
        if has_next:
            # 次の計算に入る前に、先読みの完了を待つ
            steps.append(("await", numbers[i + 1]))
    return steps
