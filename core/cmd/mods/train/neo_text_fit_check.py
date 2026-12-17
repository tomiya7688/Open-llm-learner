# 判断: 幅の判定は文字数（len）で行う。型違い（bool を含む）は TypeError、幅が 1 未満は ValueError とする。
# {"責務": "文字列の文字数が表示幅の上限以下かを判定する", "処理": "len で文字数を数え、上限以下なら問題なしを、超えれば「幅を超過」を problems に入れて返す", "引数": {"text": "判定する文字列（str）", "width": "表示幅の上限。1 以上の int（bool は不可）"}, "戻り値": "ok と problems を持つ辞書", "エラー": {"TypeError": "text が str でない、または width が int でない（bool を含む）", "ValueError": "width が 1 未満"}}
def text_fit_check(text: str, width: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    if isinstance(width, bool) or not isinstance(width, int):
        raise TypeError("width は int で指定してください")
    # 幅は 1 以上である必要がある
    if width < 1:
        raise ValueError("width は 1 以上である必要があります")
    # 上限と同じ長さまでは収まるとみなす
    if len(text) <= width:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["幅を超過"]}
