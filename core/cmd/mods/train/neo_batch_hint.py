# Neo の空き VRAM と一件あたりの使用量から、一度に入るバッチ件数の目安を求める純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: 空き VRAM が一件分に足りない時も最低 1 を返す（0 件のバッチにはしない）
# 判断: 割り切れない分は切り捨て、余りは見込まない
# 判断: bool は整数とみなさず、型違いは TypeError にする

# {"責務":{"batch_size_hint":"空き VRAM を一件あたりの使用量で割り、切り捨てた件数を最低 1 で返す"},
#  "処理":["free_mb が bool または int 以外なら TypeError にする","free_mb が 0 未満なら ValueError にする","per_sample_mb が bool または int 以外なら TypeError にする","per_sample_mb が 1 未満なら ValueError にする","free_mb を per_sample_mb で割って切り捨てる","結果が 1 未満なら 1 にして返す"],
#  "引数":{"free_mb":"空き VRAM（MB）。0 以上の整数","per_sample_mb":"一件の使用量（MB）。1 以上の整数"},
#  "戻り値":"バッチ件数の目安（1 以上の整数）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"free_mb または per_sample_mb が int でない時（bool を含む）","ValueError":"free_mb が負、または per_sample_mb が 1 未満の時"},
#  "補足":["学習の前に、メモリに収まる件数の見積もりとして使う"]}
def batch_size_hint(free_mb: int, per_sample_mb: int) -> int:
    # 型を確かめる。bool は int の一種だが、MB の値としては除く
    if isinstance(free_mb, bool) or not isinstance(free_mb, int):
        raise TypeError("free_mb は整数で指定してください")
    if isinstance(per_sample_mb, bool) or not isinstance(per_sample_mb, int):
        raise TypeError("per_sample_mb は整数で指定してください")

    # 値の範囲を確かめる
    if free_mb < 0:
        raise ValueError("free_mb は 0 以上で指定してください")
    if per_sample_mb < 1:
        raise ValueError("per_sample_mb は 1 以上で指定してください")

    # 切り捨てた件数を求め、最低 1 件にする
    count = free_mb // per_sample_mb
    return max(1, count)
