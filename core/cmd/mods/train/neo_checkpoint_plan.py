# Neo の学習チェックポイントから、再開に使う地点を選ぶ純粋な関数。ファイル I/O は行わない。標準ライブラリのみ。
# 判断: 再開地点は wanted_step 以下で最も大きいチェックポイントとする（超えた地点からは戻さない）
# 判断: checkpoints は昇順・重複なしを必須とし、崩れていれば ValueError にする（二分探索の前提を守るため）
# 判断: 空のリストは「再開地点なし」として None を返す。wanted_step が負は不正として ValueError にする

import bisect


# {"責務":{"resume_point":"チェックポイントの一覧から、指定の step 以下で最も新しい再開地点を返す"},
#  "処理":["checkpoints がリストか確かめ、要素が正の int（bool を除く）か確かめる","要素が昇順・重複なしか確かめ、崩れていれば ValueError にする","wanted_step が int か、負でないか確かめる","二分探索で wanted_step 以下の最大の要素を探し、無ければ None を返す"],
#  "引数":{"checkpoints":"正の整数のリスト（昇順・重複なし）","wanted_step":"再開したい step（0 以上の整数）"},
#  "戻り値":{"step":"wanted_step 以下で最大のチェックポイント。無ければ None"},
#  "副作用":"なし（checkpoints は変えない）",
#  "エラー":{"TypeError":"checkpoints がリストでない、要素が int でない、wanted_step が int でない時","ValueError":"要素が正の数でない、昇順・重複なしでない、wanted_step が負の時"},
#  "補足":["空のリストと、全要素が wanted_step より大きい場合は None を返す"]}
def resume_point(checkpoints, wanted_step):
    # 一覧でなければ要素を確かめられないので先に止める
    if not isinstance(checkpoints, list):
        raise TypeError("checkpoints はリストで指定してください")

    # 要素ごとに型と正の数であることを確かめる（bool は int の一種だが step としては扱わない）
    for item in checkpoints:
        if not isinstance(item, int) or isinstance(item, bool):
            raise TypeError("checkpoints の要素は整数で指定してください")
        if item <= 0:
            raise ValueError("checkpoints の要素は正の整数で指定してください")

    # 昇順かつ重複なしであることを隣同士で確かめる
    for prev, cur in zip(checkpoints, checkpoints[1:]):
        if cur <= prev:
            raise ValueError("checkpoints は昇順で重複なしに並べてください")

    # wanted_step の型と符号を確かめる
    if not isinstance(wanted_step, int) or isinstance(wanted_step, bool):
        raise TypeError("wanted_step は整数で指定してください")
    if wanted_step < 0:
        raise ValueError("wanted_step は 0 以上で指定してください")

    # wanted_step を超えない位置の直前を二分探索で求める
    index = bisect.bisect_right(checkpoints, wanted_step)
    if index == 0:
        # 一つも wanted_step 以下が無い（空を含む）
        return None
    return checkpoints[index - 1]
