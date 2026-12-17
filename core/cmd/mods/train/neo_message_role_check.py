# 判断: 未指定（None）と str 以外は TypeError とする。空文字や大文字・前後の空白つきの値は不正として problems に入れ、勝手に正規化しない。

# 受け付ける役割の一覧（チャット形式で使われる 3 種類だけ）
ALLOWED_ROLES = ("system", "user", "assistant")


# {"責務": "メッセージの役割が許可された値かを検査する", "処理": "role が str かを確認し、ALLOWED_ROLES に完全一致するかで ok と problems を決める", "引数": {"role": "検査する役割。str であること"}, "戻り値": "ok（bool）と problems（list）を持つ dict", "エラー": {"TypeError": "role が str でない（None を含む）"}}
def check_message_role(role: str) -> dict:
    # 型を先に確認する。None を文字列として扱うと「None」という誤った表示になるため、TypeError で止める
    if not isinstance(role, str):
        raise TypeError("role は str で指定してください")
    # 完全一致で比べる。大文字化や前後の空白除去はしない（入力の誤りを黙って直すと原因が見えなくなるため）
    if role in ALLOWED_ROLES:
        return {"ok": True, "problems": []}
    # 不正な値は例外にせず、問題の一覧として返す。空文字もここに入る
    # 呼び出し側は ok だけ見れば分岐でき、表示が必要なら problems を使える
    problem = "役割は system・user・assistant のいずれかです"
    return {"ok": False, "problems": [problem]}
