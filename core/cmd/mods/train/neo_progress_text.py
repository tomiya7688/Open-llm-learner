# 判断: 百分率は小数第 1 位へ四捨五入し（半分は切り上げ）、完了 0 は「0.0%」とする。範囲外の歩数は ValueError、bool を含む非 int は TypeError にする。
# 完了の歩数と全歩数（int）から「進捗 37.5%（300/800）」の形の日本語の一行を作る純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。

# {"責務":{"progress_line":"完了の歩数と全歩数から、進捗の百分率と歩数を並べた日本語の一行を作る"},
#  "処理":["done と total が bool でない int か確かめ、違えば TypeError にする","total が 1 以上か確かめ、違えば ValueError にする","done が 0 以上 total 以下か確かめ、違えば ValueError にする","整数演算だけで百分率の 10 倍（小数第 1 位まで）を求め、半分以上は切り上げる","「進捗 X.Y%（done/total）」の形に組み立てる"],
#  "引数":{"done":"完了の歩数（0 以上 total 以下の int）","total":"全歩数（1 以上の int）"},
#  "戻り値":"「進捗 37.5%（300/800）」の形の str",
#  "副作用":"なし",
#  "エラー":{"TypeError":"done または total が int でない時（bool を含む）","ValueError":"total が 1 未満、または done が 0 未満か total を超える時"},
#  "補足":["整数演算のみを使い、浮動小数点の丸め誤差を避ける","百分率の小数第 1 位は常に 1 桁で出す（例: 100% は「100.0%」）"]}
def progress_line(done: int, total: int) -> str:
    # bool は int の一種だが、歩数としては不正なので除く
    if isinstance(done, bool) or not isinstance(done, int):
        raise TypeError("done は整数で指定してください")
    if isinstance(total, bool) or not isinstance(total, int):
        raise TypeError("total は整数で指定してください")
    if total < 1:
        raise ValueError("total は 1 以上で指定してください")
    if done < 0 or done > total:
        raise ValueError("done は 0 以上 total 以下で指定してください")

    # 百分率の 10 倍（小数第 1 位まで）を四捨五入して整数で求める（例: 37.5% は 375）
    tenths = (2000 * done + total) // (2 * total)
    # 整数部と小数第 1 位に分けて文字列にする
    percent = f"{tenths // 10}.{tenths % 10}"
    return f"進捗 {percent}%（{done}/{total}）"
