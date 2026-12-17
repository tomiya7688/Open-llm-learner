# neo_step_budget_text.py: 枠ごとの歩数の計画を、表示用の行の list にする。純粋関数のみで、表示や書き込みは行わない。
# 判断: 枠番号は 1 から振る。空リストは空リストを返す。要素は bool を除く int に限り、型違いは TypeError、負の値は ValueError とする。


# {"責務": "枠ごとの歩数の計画を「枠N: M 歩」の形の行にする",
#  "処理": ["steps が list であることを確かめる", "各要素が bool でない int で、0 以上であることを確かめる", "枠番号を 1 から振って行を作る"],
#  "引数": {"steps": "枠ごとの歩数（各要素は 0 以上の int の list）"},
#  "戻り値": "「枠1: 120 歩」の形の str の list。空の入力なら空の list",
#  "エラー": {"TypeError": "steps が list でない、または要素が int でない（bool を含む）", "ValueError": "要素が負"}}
def step_budget_lines(steps: list) -> list:
    # steps が list であることを確かめる
    if not isinstance(steps, list):
        raise TypeError("steps は list である必要があります")

    lines = []
    for index, value in enumerate(steps, start=1):
        # 各要素が bool でない int で、0 以上であることを確かめる
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"枠{index} の歩数は int である必要があります")
        if value < 0:
            raise ValueError(f"枠{index} の歩数は 0 以上である必要があります")
        lines.append(f"枠{index}: {value} 歩")
    return lines
