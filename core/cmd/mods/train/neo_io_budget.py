# 1 ステップごとに読み込むバイト数から、必要な読み取り速度を計算する純粋な関数。標準ライブラリのみ。ファイル I/O やネットワークは使わない。
# 判断: 1 MB は 1,000,000 バイトとして計算する（10 進の単位に合わせる）
# 判断: mb_per_second は小数第 2 位で四捨五入する。bytes_per_second は丸めない
# 判断: bool は数として扱わない（True を 1 とみなさない）
# 判断: step_seconds は int と float のどちらも受け付ける


# {"責務":{"required_read_speed":"1 ステップあたりの読み込みバイト数と所要時間から、必要な読み取り速度を求める"},
#  "処理":["bytes_per_step が int（bool を除く）か確かめる","step_seconds が int か float（bool を除く）か確かめる","bytes_per_step が 0 以上か確かめる","step_seconds が 0 より大きいか確かめる","バイト毎秒を bytes_per_step / step_seconds で求める","MB 毎秒を 1,000,000 で割り、小数第 2 位で四捨五入する"],
#  "引数":{"bytes_per_step":"1 ステップで読み込むバイト数（0 以上）","step_seconds":"1 ステップの所要時間の秒数（0 より大きい）"},
#  "戻り値":{"bytes_per_second":"必要な読み取り速度（バイト毎秒、float）","mb_per_second":"必要な読み取り速度（MB 毎秒、小数第 2 位で四捨五入）"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"bytes_per_step が int でない、または step_seconds が int か float でない時（bool を含む）","ValueError":"bytes_per_step が負、または step_seconds が 0 以下（NaN を含む）の時"},
#  "補足":["NaN の step_seconds は 0 より大きいと判定されないため ValueError になる"]}
def required_read_speed(bytes_per_step, step_seconds):
    # バイト数は整数だけを受け付ける
    if isinstance(bytes_per_step, bool) or not isinstance(bytes_per_step, int):
        raise TypeError("bytes_per_step は int で指定してください")
    # 秒数は整数か小数で、bool は除く
    if isinstance(step_seconds, bool) or not isinstance(step_seconds, (int, float)):
        raise TypeError("step_seconds は int か float で指定してください")

    # 負のバイト数は読み込み量として成り立たない
    if bytes_per_step < 0:
        raise ValueError("bytes_per_step は 0 以上にしてください")
    # 0 秒以下では割り算ができず、NaN もここで止める
    if not step_seconds > 0:
        raise ValueError("step_seconds は 0 より大きくしてください")

    # 1 秒あたりに必要なバイト数
    bytes_per_second = bytes_per_step / step_seconds
    # 1 MB は 1,000,000 バイトとして換算し、表示用に丸める
    mb_per_second = round(bytes_per_second / 1_000_000, 2)

    return {
        "bytes_per_second": float(bytes_per_second),
        "mb_per_second": float(mb_per_second),
    }
