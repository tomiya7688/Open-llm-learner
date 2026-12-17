# Neo の学習で、今の step にチェックポイントを保存する時かを判定する純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: step が 0 の時は初期状態とみなし、every の倍数でも保存しない（False）
# 判断: every は 1 以上の整数とし、0 や負は ValueError にする
# 判断: bool は整数とみなさず、型違いは TypeError にする

# {"責務":{"is_checkpoint_due":"step が every の倍数で、1 以上の時に保存する時だと判定する"},
#  "処理":["step が bool または int 以外なら TypeError にする","every が bool または int 以外なら TypeError にする","every が 1 未満なら ValueError にする","step が 0 未満なら ValueError にする","step が 1 以上で every の倍数なら True、それ以外は False を返す"],
#  "引数":{"step":"現在の学習 step。0 以上の整数","every":"保存する間隔（step 数）。1 以上の整数"},
#  "戻り値":"保存する時なら True、そうでなければ False",
#  "副作用":"なし",
#  "エラー":{"TypeError":"step または every が int でない時（bool を含む）","ValueError":"every が 1 未満、または step が負の時"},
#  "補足":["step が 0 のときは False になる"]}
def is_checkpoint_due(step: int, every: int) -> bool:
    # 型を確かめる。bool は整数とみなさない
    if isinstance(step, bool) or not isinstance(step, int):
        raise TypeError("step は整数で指定してください")
    if isinstance(every, bool) or not isinstance(every, int):
        raise TypeError("every は整数で指定してください")

    # 値の範囲を確かめる
    if every < 1:
        raise ValueError("every は 1 以上で指定してください")
    if step < 0:
        raise ValueError("step は 0 以上で指定してください")

    # 初期状態の 0 は保存しない。それ以外は every の倍数で判定する
    return step >= 1 and step % every == 0
