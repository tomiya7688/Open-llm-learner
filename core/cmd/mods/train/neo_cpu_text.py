# Neo の使用するコア数と全コア数から「コア 2/4 を使用」の 1 行の文字列を作る純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。
# 判断: 使用するコア数と全コア数は 1 以上の int のみ受け付け、0 以下は ValueError にする
# 判断: 使用するコア数が全コア数を超える時は ValueError にする（仕様どおり）
# 判断: bool・float・str は数値として不正なので TypeError にする

from __future__ import annotations


# {"責務":{"_check_int_min1":"値が bool を除く int で 1 以上か確かめる"},
#  "処理":["bool または int でなければ TypeError にする","1 未満なら ValueError にする"],
#  "引数":{"name":"エラー文に出す引数名","value":"確かめる値"},
#  "戻り値":"なし（不正な時は例外を投げる）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"value が int でない時（bool を含む）","ValueError":"value が 1 未満の時"},
#  "補足":["全コア数との大小関係は呼び出し側で確かめる"]}
def _check_int_min1(name: str, value) -> None:
    # bool は int の一種だが、コア数としては不正なので除く
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(name + " は整数で指定してください")
    if value < 1:
        raise ValueError(name + " は 1 以上で指定してください")


# {"責務":{"cpu_line":"使用するコア数と全コア数を「コア 2/4 を使用」の 1 行の文字列にする"},
#  "処理":["used が bool を除く int か、1 以上か確かめる","total が bool を除く int か、1 以上か確かめる","used が total を超えていないか確かめ、超えていれば ValueError にする","「コア 使用数/全数 を使用」の形で返す"],
#  "引数":{"used":"使用するコア数（1 以上の整数）","total":"全コア数（1 以上の整数。used 以上であること）"},
#  "戻り値":"「コア 2/4 を使用」の形の 1 行の文字列",
#  "副作用":"なし",
#  "エラー":{"TypeError":"used または total が int でない時（bool・float・str を含む）","ValueError":"used または total が 1 未満の時、used が total を超える時"},
#  "補足":["used と total が等しい時は「コア 4/4 を使用」になる"]}
def cpu_line(used: int, total: int) -> str:
    # 使用するコア数の型と下限を確かめる
    _check_int_min1("used", used)

    # 全コア数の型と下限を確かめる
    _check_int_min1("total", total)

    # 使用するコア数が全コア数を超えていないか確かめる
    if used > total:
        raise ValueError("used は total 以下で指定してください")

    # 仕様の表記に並べて 1 行にする
    return "コア " + str(used) + "/" + str(total) + " を使用"
