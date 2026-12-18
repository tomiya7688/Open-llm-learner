# 判断: 純粋関数。副作用なし。
# ドロップアウトの割合（float）が 0.0 以上 0.5 以下か検査する（U9403）。
# 外部への通信・時刻の取得・保存は行わない。

_MIN_RATE = 0.0
_MAX_RATE = 0.5


# {"責務":"ドロップアウトの割合が 0.0 以上 0.5 以下か検査する","処理":["値が数（bool を除く int または float）かを確かめる","範囲の外や NaN なら problems に入れる"],"引数":{"rate":"ドロップアウトの割合（float）"},"戻り値":{"ok":"問題がなければ true","problems":"問題の説明の一覧"},"エラー":"数でない時（bool を含む）は TypeError"}
def neo_train_dropout_check(rate):
    # bool は int の一種だが、割合の値としては扱わず拒否する
    if isinstance(rate, bool) or not isinstance(rate, (int, float)):
        raise TypeError("ドロップアウトの割合は float で指定してください")
    problems = []
    # NaN は比較が偽になるので、範囲内と確かめる形で判定する
    if not (_MIN_RATE <= rate <= _MAX_RATE):
        problems.append("ドロップアウトの割合は 0.0 以上 0.5 以下にしてください")
    return {"ok": not problems, "problems": problems}
