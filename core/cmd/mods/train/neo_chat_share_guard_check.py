# 判断: 純粋関数。副作用なし。
# {"責務":"会話の書き出しに個人情報が含まれるおそれがないかを判定し、疑いがあれば問題を返す","処理":"message_count と has_personal_info の型と範囲を確認し、個人情報の疑いが True なら problems に「個人情報を含むおそれ」を入れ、それ以外は ok を返す","引数":{"message_count":"書き出しに含まれる発言の数。0 以上の int","has_personal_info":"個人情報の疑いがあるかどうか。bool"},"戻り値":"{\"ok\": bool, \"problems\": [...]} の dict","エラー":{"TypeError":"message_count が int でない（bool を含む）、または has_personal_info が bool でない","ValueError":"message_count が負"}}
def chat_share_guard_check(message_count: int, has_personal_info: bool) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(message_count, bool) or not isinstance(message_count, int):
        raise TypeError("message_count は int で指定してください")
    if not isinstance(has_personal_info, bool):
        raise TypeError("has_personal_info は bool で指定してください")
    # 範囲を確認する
    if message_count < 0:
        raise ValueError("message_count は 0 以上である必要があります")
    # 個人情報の疑いがあれば問題を記録し、なければ ok とする
    if has_personal_info:
        return {"ok": False, "problems": ["個人情報を含むおそれ"]}
    return {"ok": True, "problems": []}
