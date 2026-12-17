# 歩数からチェックポイント名（0 埋め 8 桁の step-NNNNNNNN）を作る純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。
# 判断: 歩数は 0 以上 99999999 以下の int（bool を除く）だけを受け付け、8 桁に収まらない値は桁を崩さないため ValueError にする

from __future__ import annotations


# 名前の桁数（0 埋めの幅）と、表せる最大の歩数
NAME_DIGITS = 8
MAX_STEP = 10 ** NAME_DIGITS - 1


# {"責務":{"checkpoint_name":"歩数から 0 埋め 8 桁のチェックポイント名を作る"},
#  "処理":["step が int（bool を除く）か確かめ、違えば TypeError にする","0 未満または MAX_STEP を超える時は ValueError にする","8 桁の 0 埋めで step-NNNNNNNN の形の名前を作る"],
#  "引数":{"step":"歩数（0 以上 99999999 以下の整数）"},
#  "戻り値":{"name":"チェックポイント名（例: 100 なら step-00000100）"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"step が int でない時（bool を含む）","ValueError":"step が負の時、または 99999999 を超える時"},
#  "補足":["8 桁を超える歩数は桁が崩れ、名前の並び順が狂うため拒否する"]}
def checkpoint_name(step: int) -> str:
    # 型を確かめる（bool は int の一種だが、歩数としては不正なので除く）
    if isinstance(step, bool) or not isinstance(step, int):
        raise TypeError("step は整数で指定してください")

    # 範囲を確かめる（負の歩数と 8 桁を超える歩数は拒否する）
    if step < 0:
        raise ValueError("step は 0 以上で指定してください")
    if step > MAX_STEP:
        raise ValueError("step は " + str(MAX_STEP) + " 以下で指定してください")

    # 8 桁の 0 埋めで名前を作る
    return "step-" + str(step).zfill(NAME_DIGITS)
