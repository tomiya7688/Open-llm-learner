# 判断: 純粋関数。副作用なし。
# 一度に作る画像の件数が範囲内かを検査する。

# 一度に作れる画像の件数の下限と上限
BATCH_MIN = 1
BATCH_MAX = 4


# {"責務":"一度に作る画像の件数が範囲内かを検査する","処理":"bool と int 以外を TypeError にし、1 以上 4 以下なら ok とする。範囲外は problems に入れる","引数":{"count":"一度に作る画像の件数（int）"},"戻り値":"ok（bool）と problems（str の一覧）を持つ辞書","エラー":{"TypeError":"count が int 以外、または bool"}}
def neo_chat_image_batch_check(count: int) -> dict:
    # bool は int の部分類なので、int 判定の前に明示的に弾く
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 範囲外の件数は問題として記録する
    problems = []
    if not (BATCH_MIN <= count <= BATCH_MAX):
        problems.append("一度に作る画像は 1 枚以上 4 枚以下にしてください")
    return {"ok": not problems, "problems": problems}
