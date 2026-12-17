# Neo で先読みする層の計画を作る純粋な関数。使用順の何歩先の層を読むかを決める。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: 先読みは「今の使用番号 i の lookahead 歩先の層」を、使用番号 i の時点で読む計画とする
# 判断: 先読みの歩数 lookahead は 1 以上の整数だけを受け付け、0 以下は ValueError にする
# 判断: 列の範囲の外（i + lookahead が列の長さ以上）になる使用番号には計画を出さない
# 判断: 列が lookahead より短い時、または空の時は空の配列を返す

from __future__ import annotations


# {"責務":{"_check_int":"整数の引数の型と最小値を確かめる"},
#  "処理":["bool を含めて int か確かめ、違えば TypeError にする","最小値より小さければ ValueError にする"],
#  "引数":{"name":"エラー文に出す引数名","value":"確かめる値","minimum":"許される最小値"},
#  "戻り値":"なし（不正な時は例外を投げる）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"value が int でない時（bool を含む）","ValueError":"value が minimum より小さい時"},
#  "補足":["lookahead の型と範囲を確かめるために使う"]}
def _check_int(name: str, value, minimum: int) -> None:
    # bool は int の一種だが、歩数としては不正なので除く
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(name + " は整数で指定してください")
    if value < minimum:
        raise ValueError(name + " は " + str(minimum) + " 以上で指定してください")


# {"責務":{"prefetch_plan":"使用順の各使用番号について、何歩先の層を先読みするかの計画を返す"},
#  "処理":["use_sequence が配列か確かめる","lookahead が 1 以上の整数か確かめる","i が 0 から（列の長さ − lookahead − 1）までの各使用番号について、i + lookahead の層を先読みの対象にする"],
#  "引数":{"use_sequence":"層の番号を使う順に並べた配列","lookahead":"何歩先の層を先読みするか（1 以上）"},
#  "戻り値":"要素が {at_step・prefetch} の辞書の配列。at_step は今の使用番号、prefetch は先読みする層の番号",
#  "副作用":"なし（引数の配列は変えない）",
#  "エラー":{"TypeError":"use_sequence が配列でない時、または lookahead が整数でない時","ValueError":"lookahead が 1 未満の時"},
#  "補足":["列が空、または lookahead が列の長さ以上なら空の配列を返す"]}
def prefetch_plan(use_sequence: list[int], lookahead: int) -> list[dict]:
    # 使用順の型を確かめる
    if not isinstance(use_sequence, list):
        raise TypeError("use_sequence は配列で指定してください")

    # 歩数を確かめる
    _check_int("lookahead", lookahead, 1)

    # 範囲の内側（i + lookahead が列の中）だけに計画を出す
    plan = []
    for i in range(len(use_sequence) - lookahead):
        plan.append({"at_step": i, "prefetch": use_sequence[i + lookahead]})
    return plan
