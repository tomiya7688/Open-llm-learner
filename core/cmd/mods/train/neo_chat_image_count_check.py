# 判断: 純粋関数。副作用なし。
# 添付の枚数が上限以下かを検査する。


# {"責務":"整数の引数が bool でない int であり、下限以上かを確かめる","処理":"bool と int 以外を TypeError にし、下限未満を ValueError にする","引数":{"value":"検査する値","name":"エラー文に使う引数名","minimum":"許す最小値"},"戻り値":"なし（問題があれば例外）","エラー":{"TypeError":"int 以外、または bool","ValueError":"下限未満"}}
def _require_int(value, name: str, minimum: int) -> None:
    # bool は int の部分類なので、int 判定の前に明示的に弾く
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} は int で指定してください")
    # 下限未満は仕様外の値として例外にする
    if value < minimum:
        raise ValueError(f"{name} は {minimum} 以上で指定してください")


# {"責務":"添付の枚数を上限と比べ、ok と問題の一覧を返す","処理":"型と範囲を検査し、枚数が上限を超えたら problems に「添付が多すぎる」を入れる","引数":{"count":"添付の枚数（int、0 以上）","limit":"上限（int、1 以上）"},"戻り値":"ok（bool）と problems（str の一覧）を持つ辞書","エラー":{"TypeError":"引数が int 以外、または bool","ValueError":"枚数が 0 未満、または上限が 1 未満"}}
def neo_chat_image_count_check(count: int, limit: int) -> dict:
    # 型と範囲を先に確かめ、不正な値で比較しない
    _require_int(count, "count", 0)
    _require_int(limit, "limit", 1)
    # 上限以下なら問題なし、超えたら問題を1件入れる
    problems = []
    if count > limit:
        problems.append("添付が多すぎる")
    return {"ok": not problems, "problems": problems}
