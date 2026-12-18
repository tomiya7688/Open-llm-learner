# 判断: 純粋関数。副作用なし。
# 評価の間隔（手数）が 1 以上 100000 以下かを確かめ、範囲外は problems に入れて返す（U9407）。
_MIN_EVERY = 1
_MAX_EVERY = 100000


# {"責務":"評価の間隔（手数）が許される範囲にあるかを確かめる","処理":"every が int（bool を除く）かを確かめ、1 以上 100000 以下なら ok、範囲外なら問題を一件 problems に入れる","引数":{"every":"評価の間隔（手数）。int"},"戻り値":{"ok":"問題がなければ true","problems":"見つかった問題の文字列のリスト（問題がなければ空）"},"エラー":{"TypeError":"every が int でない（bool を含む）"}}
def neo_train_eval_every_check(every: int) -> dict:
    # bool は int の一種なので、間隔として誤って通さないために先に除く
    if isinstance(every, bool) or not isinstance(every, int):
        raise TypeError("every は int で指定してください")
    problems = []
    # 範囲外は問題として集める（例外にはしない）
    if every < _MIN_EVERY or every > _MAX_EVERY:
        problems.append(f"評価の間隔は {_MIN_EVERY} 以上 {_MAX_EVERY} 以下で指定してください")
    return {"ok": not problems, "problems": problems}
