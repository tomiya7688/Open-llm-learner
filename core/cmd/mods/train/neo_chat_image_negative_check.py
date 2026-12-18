# 判断: 純粋関数。副作用なし。
# 否定の指示（str）が上限の文字数以下かを検査する。

# 否定の指示の上限文字数
_MAX_LENGTH = 1000


# {"責務":"引数が str であることを確かめる","処理":"str 以外を TypeError にする","引数":{"value":"検査する値","name":"エラー文に使う引数名"},"戻り値":"なし（問題があれば例外）","エラー":{"TypeError":"str 以外"}}
def _require_str(value, name: str) -> None:
    # 文字列以外は型違いとして例外にする
    if not isinstance(value, str):
        raise TypeError(f"{name} は str で指定してください")


# {"責務":"否定の指示が上限の文字数以下かを検査し、ok と問題の一覧を返す","処理":"型を検査し、1000 文字以下なら ok、超えたら problems に「否定の指示が長すぎる」を入れる","引数":{"negative":"否定の指示（str）"},"戻り値":"ok（bool）と problems（str の一覧）を持つ辞書","エラー":{"TypeError":"negative が str 以外"}}
def neo_chat_image_negative_check(negative: str) -> dict:
    # 型を先に確かめる
    _require_str(negative, "negative")
    # 上限を超えたら問題を1件入れる
    problems = []
    if len(negative) > _MAX_LENGTH:
        problems.append("否定の指示が長すぎる")
    return {"ok": not problems, "problems": problems}
