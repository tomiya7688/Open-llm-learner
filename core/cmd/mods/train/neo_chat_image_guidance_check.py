# 判断: 純粋関数。副作用なし。
# 画像の指示の強さ（float）が許す範囲かを検査する。

# 指示の強さの下限と上限
_MIN_GUIDANCE = 1.0
_MAX_GUIDANCE = 20.0


# {"責務":"引数が bool でない float であることを確かめる","処理":"float 以外と bool を TypeError にする","引数":{"value":"検査する値","name":"エラー文に使う引数名"},"戻り値":"なし（問題があれば例外）","エラー":{"TypeError":"float 以外、または bool"}}
def _require_float(value, name: str) -> None:
    # bool は int の部分類で float ではないが、念のため明示的に型を確かめる
    if isinstance(value, bool) or not isinstance(value, float):
        raise TypeError(f"{name} は float で指定してください")


# {"責務":"画像の指示の強さが範囲内かを検査し、ok と問題の一覧を返す","処理":"型を検査し、1.0 以上 20.0 以下なら ok、範囲外なら problems に「指示の強さが範囲外」を入れる","引数":{"guidance":"画像の指示の強さ（float）"},"戻り値":"ok（bool）と problems（str の一覧）を持つ辞書","エラー":{"TypeError":"guidance が float 以外、または bool"}}
def neo_chat_image_guidance_check(guidance: float) -> dict:
    # 型を先に確かめる
    _require_float(guidance, "guidance")
    # NaN は比較が偽になるため、範囲外として扱われる
    problems = []
    if not (_MIN_GUIDANCE <= guidance <= _MAX_GUIDANCE):
        problems.append("指示の強さが範囲外")
    return {"ok": not problems, "problems": problems}
