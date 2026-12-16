# 卵のパック数を求める（U4612）。卵の数と一パックの個数を引数で受け取り、必要なパック数を返す。
# 外部への通信・保存は行わない。
# {"責務":{"module":"卵の数と一パックの個数から必要なパック数を求める"},
#  "処理":["egg_packs_needed: 数と個数を検査し、個数で割って余りがあれば一つ増やす"],
#  "補足":"余りが出た卵も買うため、切り上げとする。個数は呼び出し側が渡し、既定値は持たない。"}


# {"責務":{"egg_packs_needed":"卵の数と一パックの個数から必要なパック数を求める"},
#  "処理":["数が整数で 0 以上か確かめる","個数が整数で 1 以上か確かめる","数を個数で割り、余りがあれば一つ増やす"],
#  "引数":{"eggs":"卵の数（整数、0 以上）","per_pack":"一パックの個数（整数、1 以上）"},
#  "戻り値":{"packs":"必要なパック数（整数）"},
#  "エラー":"数または個数が整数でない、数が負、個数が 1 未満の時は ValueError"}
def egg_packs_needed(eggs, per_pack):
    # bool は整数として扱わず、数量として誤って通さないように拒否する
    if isinstance(eggs, bool) or not isinstance(eggs, int):
        raise ValueError("卵の数は整数で指定してください")
    if isinstance(per_pack, bool) or not isinstance(per_pack, int):
        raise ValueError("一パックの個数は整数で指定してください")
    if eggs < 0:
        raise ValueError("卵の数は 0 以上で指定してください")
    if per_pack < 1:
        raise ValueError("一パックの個数は 1 以上で指定してください")

    # 商を求め、余りがあれば一パック追加する（切り上げ）
    packs, remainder = divmod(eggs, per_pack)
    if remainder:
        packs += 1
    return packs
