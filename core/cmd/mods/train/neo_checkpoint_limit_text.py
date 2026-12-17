# 判断: keep は 1 以上の int に限り、bool・小数・文字列は TypeError、0 以下は ValueError にする
# 判断: limit_gb は有限で 0 より大きい int か float に限り、bool・文字列は TypeError、0 以下・NaN・無限大は ValueError にする
# 判断: limit_gb は小数第 1 位に四捨五入して表示し、0.04 のように 0.0 へ丸まる小さい値もそのまま「0.0GB」と表示する
# Neo のチェックポイント保持設定（保持件数と容量上限）を、人が読む一行の文字列にする純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。
import math


# {"責務":{"limit_line":"保持件数と容量上限から「保持 N 件・上限 X.XGB」の一行を作る"},
#  "処理":["keep が bool でない int か確かめ、違えば TypeError にする","keep が 1 未満なら ValueError にする","limit_gb が bool でない int か float か確かめ、違えば TypeError にする","limit_gb を float にし、有限で 0 より大きいか確かめ、違えば ValueError にする","limit_gb を小数第 1 位に丸めて一行の文字列を組み立てる"],
#  "引数":{"keep":"保持するチェックポイントの件数（1 以上の int）","limit_gb":"容量の上限（GB。有限で 0 より大きい int か float）"},
#  "戻り値":"「保持 5 件・上限 2.0GB」の形の文字列（改行なし）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"keep が int でない（bool を含む）時、または limit_gb が int・float でない（bool を含む）時","ValueError":"keep が 1 未満の時、または limit_gb が 0 以下・NaN・無限大の時"},
#  "補足":["表示は設定画面の一行に使う想定で、数値の形式以外は変換しない"]}
def limit_line(keep: int, limit_gb: float) -> str:
    # bool は int の一種だが、件数としては不正なので除く
    if isinstance(keep, bool) or not isinstance(keep, int):
        raise TypeError("keep は整数で指定してください")
    if keep < 1:
        raise ValueError("keep は 1 以上で指定してください")

    # bool は数値とみなさないので、先に型を確かめる
    if isinstance(limit_gb, bool) or not isinstance(limit_gb, (int, float)):
        raise TypeError("limit_gb は数値で指定してください")
    try:
        value = float(limit_gb)
    except OverflowError as exc:
        # 大きすぎる int は float にできないので、有限でない値として扱う
        raise ValueError("limit_gb は有限の値で指定してください") from exc
    if not math.isfinite(value) or value <= 0:
        raise ValueError("limit_gb は 0 より大きい有限の値で指定してください")

    # 表示は小数第 1 位までにする
    return f"保持 {keep} 件・上限 {value:.1f}GB"
