# 判断: every と total は bool を含む非 int を TypeError、1 未満と every が total を超える場合を ValueError にし、歩数は桁区切りなしで表す。
"""評価間隔の表示行を作る純粋関数。"""


# {
#   "責務": "評価を行う歩数の間隔と総歩数から「評価: N 歩ごと（全 M 歩）」の表示行を作る",
#   "処理": "every と total の型と範囲を検査し、両方の値を埋め込んだ一行の文字列を作る",
#   "引数": {
#     "every": "評価の間隔（int、1 以上、bool 不可）",
#     "total": "総歩数（int、1 以上、bool 不可、every 以上）"
#   },
#   "戻り値": "例: 評価: 100 歩ごと（全 1000 歩） という一行（str）",
#   "エラー": {
#     "TypeError": "every または total が int でない（bool を含む）",
#     "ValueError": "every または total が 1 未満、または every が total を超える"
#   }
# }
def eval_every_line(every: int, total: int) -> str:
    # 型を先に検査する（bool は数値とみなさない）
    if isinstance(every, bool) or not isinstance(every, int):
        raise TypeError("every は int である必要があります")
    if isinstance(total, bool) or not isinstance(total, int):
        raise TypeError("total は int である必要があります")

    # 値の範囲を検査する
    if every < 1:
        raise ValueError("every は 1 以上である必要があります")
    if total < 1:
        raise ValueError("total は 1 以上である必要があります")
    if every > total:
        raise ValueError("every は total を超えられません")

    return f"評価: {every} 歩ごと（全 {total} 歩）"
