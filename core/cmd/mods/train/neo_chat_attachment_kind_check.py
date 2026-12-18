# 判断: 純粋関数。副作用なし。


# {"責務": "添付の種類が使えるかを確かめる", "処理": "種類が image・text・audio のいずれかなら ok にし、それ以外は問題を一覧に入れる", "引数": {"kind": "添付の種類（str）"}, "戻り値": "ok（bool）と problems（問題の文字列の list）を持つ dict", "エラー": {"TypeError": "str 以外"}}
def neo_chat_attachment_kind_check(kind: str) -> dict:
    # str 以外は種類として扱わず型エラーにする
    if not isinstance(kind, str):
        raise TypeError("kind は str で指定してください")
    problems = []
    # 対応する種類は image・text・audio の 3 つだけ
    if kind not in ("image", "text", "audio"):
        problems.append("添付の種類は image・text・audio のいずれかにしてください")
    return {"ok": not problems, "problems": problems}
