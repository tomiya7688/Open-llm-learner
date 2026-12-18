# 判断: 純粋関数。副作用なし。
# 画像の縦横比が対応しているかを検査する。

# 対応する縦横比の一覧
ALLOWED_ASPECTS = ("1:1", "4:3", "16:9", "3:4", "9:16")


# {"責務":"画像の縦横比が対応する値かを検査する","処理":"str 以外を TypeError にし、対応する縦横比なら ok とする。対応外は problems に入れる","引数":{"aspect":"縦横比の文字列"},"戻り値":"ok（bool）と problems（str の一覧）を持つ辞書","エラー":{"TypeError":"aspect が str 以外"}}
def neo_chat_image_aspect_check(aspect: str) -> dict:
    # 型を先に確かめ、不正な型では比較しない
    if not isinstance(aspect, str):
        raise TypeError("aspect は str で指定してください")
    # 一覧にない縦横比は問題として記録する
    problems = []
    if aspect not in ALLOWED_ASPECTS:
        problems.append("画像の縦横比は 1:1・4:3・16:9・3:4・9:16 のいずれかにしてください")
    return {"ok": not problems, "problems": problems}
