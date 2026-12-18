# 判断: 純粋関数。副作用なし。
# 評価の間隔（手数）を「N 手ごとに評価」の一行にする（U9408）。型と範囲を先に確かめ、範囲外は ValueError にする。
_MIN_EVERY = 1
_MAX_EVERY = 100000


# {"責務":"評価の間隔（手数）を「N 手ごとに評価」の一行にする","処理":"every が int（bool を除く）かを確かめ、1 以上 100000 以下かを確かめてから文字列を作る","引数":{"every":"評価の間隔（手数）。int で 1 以上 100000 以下"},"戻り値":"「N 手ごとに評価」の文字列","エラー":{"TypeError":"every が int でない（bool を含む）","ValueError":"every が 1 未満または 100000 を超える"}}
def neo_train_eval_every_text(every: int) -> str:
    # bool は int の一種なので、間隔として誤って通さないために先に除く
    if isinstance(every, bool) or not isinstance(every, int):
        raise TypeError("every は int で指定してください")
    # 範囲外は表示の前に拒否する
    if every < _MIN_EVERY or every > _MAX_EVERY:
        raise ValueError(f"every は {_MIN_EVERY} 以上 {_MAX_EVERY} 以下で指定してください")
    return f"{every} 手ごとに評価"
