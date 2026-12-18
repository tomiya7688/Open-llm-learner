# 判断: 純粋関数。副作用なし。
# 重みの減衰（float）が 0.0 以上 0.5 以下か検査する（U9401）。
# 外部への通信・時刻の取得・保存は行わない。

_MIN_DECAY = 0.0
_MAX_DECAY = 0.5


# {"責務":"重みの減衰が 0.0 以上 0.5 以下か検査する","処理":["値が数（bool を除く int または float）かを確かめる","範囲の外や NaN なら problems に入れる"],"引数":{"decay":"重みの減衰（float）"},"戻り値":{"ok":"問題がなければ true","problems":"問題の説明の一覧"},"エラー":"数でない時（bool を含む）は TypeError"}
def neo_train_weight_decay_check(decay):
    # bool は int の一種だが、減衰の値としては扱わず拒否する
    if isinstance(decay, bool) or not isinstance(decay, (int, float)):
        raise TypeError("重みの減衰は float で指定してください")
    problems = []
    # NaN は比較が偽になるので、範囲内と確かめる形で判定する
    if not (_MIN_DECAY <= decay <= _MAX_DECAY):
        problems.append("重みの減衰は 0.0 以上 0.5 以下にしてください")
    return {"ok": not problems, "problems": problems}
