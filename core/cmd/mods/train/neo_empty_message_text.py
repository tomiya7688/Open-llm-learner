# 判断: 種類の対応表で「○○がありません」の文を返す。表に無い種類は仕様どおり ValueError、型違いは TypeError とする。
# {"責務": "一覧が空のときの案内文を種類ごとに作る", "処理": "kind を models・datasets・chats の対応表で「モデルがありません」「データセットがありません」「チャットがありません」に変換する", "引数": {"kind": "種類。models・datasets・chats のいずれかの str"}, "戻り値": "日本語の案内文（str）", "エラー": {"TypeError": "kind が str でない", "ValueError": "kind が表に無い"}}
def neo_empty_message_text(kind: str) -> str:
    # 型を先に確認する
    if not isinstance(kind, str):
        raise TypeError("kind は str で指定してください")
    # 対応表で案内文を引く
    messages = {
        "models": "モデルがありません",
        "datasets": "データセットがありません",
        "chats": "チャットがありません",
    }
    if kind not in messages:
        raise ValueError("kind は models・datasets・chats のいずれかである必要があります")
    return messages[kind]
