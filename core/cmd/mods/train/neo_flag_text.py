# 真偽の値（bool）を「はい」「いいえ」の日本語の文字列にする純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。
# 判断: bool 以外（1 や "yes" など、bool の代わりになる値を含む）は TypeError にし、変換は行わない

# {"責務":{"flag_text":"真偽の値を「はい」または「いいえ」の文字列にする"},
#  "処理":["flag が bool か確かめ、違えば TypeError にする","True なら「はい」、False なら「いいえ」を返す"],
#  "引数":{"flag":"真偽の値（bool）"},
#  "戻り値":"「はい」または「いいえ」",
#  "副作用":"なし",
#  "エラー":{"TypeError":"bool でない時（1 や 0 などの int を含む）"},
#  "補足":["int の 1 や 0 は bool の代わりに使えるが、曖昧さを避けるため拒否する"]}
def flag_text(flag: bool) -> str:
    # bool 以外は表示の意味が定まらないので拒否する
    if not isinstance(flag, bool):
        raise TypeError("flag は bool で指定してください")
    # 真は「はい」、偽は「いいえ」
    if flag:
        return "はい"
    return "いいえ"
