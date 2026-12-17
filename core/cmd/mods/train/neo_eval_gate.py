# Neo の評価の判定を行う純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: 差の大きさ（abs(diff)）が 2 × 標準偏差 より大きい時だけ「差あり」とし、それ以外（等しい時を含む）は「保留」とする
# 判断: 標準偏差が 0 の時は、2 × 0 = 0 との比較になる。差が 0 なら「保留」、差が 0 でなければ「差あり」になる
# 判断: diff と pooled_stdev は int か float を受け付け、bool は型違いとして TypeError にする
# 判断: NaN と無限大は数値として扱えないので ValueError にする
# 判断: reason は判定に使った差と標準偏差の値を含む日本語の文にする

import math


# {"責務":{"_check_number":"数値の引数の型と有限性を確かめる"},
#  "処理":["bool を含めて int か float か確かめ、違えば TypeError にする","NaN と無限大を除き、あれば ValueError にする"],
#  "引数":{"name":"エラー文に出す引数名","value":"確かめる値"},
#  "戻り値":"なし（不正な時は例外を投げる）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"value が int か float でない時（bool を含む）","ValueError":"value が NaN または無限大の時"},
#  "補足":["judge の diff と pooled_stdev の確認に使う"]}
def _check_number(name: str, value) -> None:
    # bool は int の一種だが、数値の差としては不正なので除く
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(name + " は数値（int か float）で指定してください")
    # NaN と無限大は差の比較ができないので除く
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError(name + " は有限の数値で指定してください")


# {"責務":{"judge":"2 つの群の差と合併標準偏差から、差ありか保留かを判定する"},
#  "処理":["diff と pooled_stdev の型と有限性を確かめる","pooled_stdev が負なら ValueError にする","abs(diff) と 2 × pooled_stdev を比べる","大きければ「差あり」、そうでなければ「保留」にする","判定に使った値を含む理由の文を組み立てる"],
#  "引数":{"diff":"2 つの群の平均の差","pooled_stdev":"合併標準偏差（0 以上）"},
#  "戻り値":{"verdict":"「差あり」か「保留」","reason":"判定の理由の日本語の文"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"diff または pooled_stdev が数値でない時","ValueError":"pooled_stdev が負の時、または値が NaN か無限大の時"},
#  "補足":["「保留」の理由には「反証も支持もできない」を含める"]}
def judge(diff: float, pooled_stdev: float) -> dict:
    # 型と有限性を確かめる
    _check_number("diff", diff)
    _check_number("pooled_stdev", pooled_stdev)

    # 標準偏差は負にならない
    if pooled_stdev < 0:
        raise ValueError("pooled_stdev は 0 以上で指定してください")

    # 差の大きさと、2 × 標準偏差 を比べる
    gap = abs(diff)
    threshold = 2 * pooled_stdev

    # 差が threshold より大きい時だけ「差あり」
    if gap > threshold:
        return {
            "verdict": "差あり",
            "reason": "差の大きさ " + str(gap) + " が 2 × 標準偏差 " + str(pooled_stdev)
            + "（" + str(threshold) + "）より大きいため、差があると判定しました。",
        }

    # それ以外は「保留」。差がないとは言い切れない
    return {
        "verdict": "保留",
        "reason": "差の大きさ " + str(gap) + " が 2 × 標準偏差 " + str(pooled_stdev)
        + "（" + str(threshold) + "）以下のため、差ありとは言えません。反証も支持もできないので保留にします。",
    }
