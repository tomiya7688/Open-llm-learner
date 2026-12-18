# 判断: 純粋関数。副作用なし。
# 生成画像の件数が上限（16 枚）以下かを検査する。

# 生成画像の件数の上限
_IMAGE_COUNT_MAX = 16


# {"責務":"整数の引数が bool でない int であり、下限以上かを確かめる","処理":"bool と int 以外を TypeError にし、下限未満を ValueError にする","引数":{"value":"検査する値","name":"エラー文に使う引数名","minimum":"許す最小値"},"戻り値":"なし（問題があれば例外）","エラー":{"TypeError":"int 以外、または bool","ValueError":"下限未満"}}
def _require_int(value, name: str, minimum: int) -> None:
    # bool は int の部分類なので、int 判定の前に明示的に弾く
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} は int で指定してください")
    # 下限未満は仕様外の値として例外にする
    if value < minimum:
        raise ValueError(f"{name} は {minimum} 以上で指定してください")


# {"責務":"生成画像の件数が 0 以上 16 以下かを検査し、ok と問題の一覧を返す","処理":"型と下限を検査し、件数が 16 を超えたら problems に「画像が多すぎる」を入れる","引数":{"count":"生成画像の件数（int、0 以上）"},"戻り値":"ok（bool）と problems（str の一覧）を持つ辞書","エラー":{"TypeError":"count が int 以外、または bool","ValueError":"count が 0 未満"}}
def neo_chat_image_count_check_u9317(count: int) -> dict:
    # 型と下限を先に確かめ、不正な値で比較しない
    _require_int(count, "count", 0)
    # 上限以下なら問題なし、超えたら問題を1件入れる
    problems = []
    if count > _IMAGE_COUNT_MAX:
        problems.append("画像が多すぎる")
    return {"ok": not problems, "problems": problems}
