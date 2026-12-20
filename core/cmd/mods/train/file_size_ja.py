# バイト数を「1.5 MB」のような短い日本語向けの表記にする純粋関数を定義する。
# {"責務":{"module":"バイト数を B・KB・MB・GB の短い表記（1024 倍単位、小数第 1 位まで）にする"},
#  "処理":["型と負数を検査する","1024 未満は B の整数表記にする","1024 以上は KB・MB・GB のどれかを選び、小数第 1 位で四捨五入する","四捨五入で 1024 に達したら一段上の単位にする"]}
import numbers

# 単位の並び。添字 i の単位は 1024 の i 乗バイトを表す。
UNITS = ("B", "KB", "MB", "GB")


# {"責務":{"format_file_size_ja":"バイト数を短い日本語向けの表記（例: 1.5 MB）にする"},
#  "処理":["bool を含む非 int を TypeError にする","負数を ValueError にする","1024 未満は B の整数表記を返す","KB から順に、小数第 1 位へ四捨五入した値が 1024 未満になる単位を選ぶ","末尾の 0 と小数点を取り除いて単位を付ける"],
#  "引数":{"num_bytes":"バイト数（int、0 以上）"},
#  "戻り値":"表記の文字列（例: 0 B、1.5 KB、1 MB、1 GB）",
#  "エラー":{"ValueError":"num_bytes が負のとき","TypeError":"num_bytes が int でないとき（bool を含む）"},
#  "補足":["単位は GB が最大で、それ以上も GB の整数倍で表す","小数は整数演算で求め、浮動小数点の誤差を避ける"]}
def format_file_size_ja(num_bytes):
    # bool は int の部分型なので、先に明示的に弾く
    if isinstance(num_bytes, bool) or not isinstance(num_bytes, numbers.Integral):
        raise TypeError("num_bytes は int で指定してください")
    n = int(num_bytes)
    if n < 0:
        raise ValueError("num_bytes は 0 以上で指定してください")

    # 1024 未満はそのままバイト数を表す
    if n < 1024:
        return f"{n} B"

    # 1 段目の単位（KB）から見て、小数第 1 位へ四捨五入した値が 1024 未満で止まる単位を探す
    index = 1
    while True:
        divisor = 1024 ** index
        # 「n / divisor を小数第 1 位で四捨五入した値」を 10 倍の整数で表す（切り上げ境界は半分を加える）
        tenths = (n * 20 + divisor) // (2 * divisor)
        # 最大単位（GB）に達したら、そこで打ち切る
        if tenths < 1024 * 10 or index == len(UNITS) - 1:
            break
        index += 1

    # 10 倍の整数を、整数部と小数第 1 位に分ける
    whole, frac = divmod(tenths, 10)
    # 小数第 1 位が 0 なら小数点を付けない
    if frac == 0:
        text = str(whole)
    else:
        text = f"{whole}.{frac}"
    return f"{text} {UNITS[index]}"
