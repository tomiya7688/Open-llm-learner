# 判断: 役割は user・assistant・system の 3 種類だけを受け付け、大文字小文字と前後の空白は区別する。未知の役割は ValueError とする。

# 役割名と表示名の対応表
_ROLE_LABELS = {"user": "あなた", "assistant": "アシスタント", "system": "システム"}


# {"責務": "チャットの役割名を画面に出す日本語の表示名にする", "処理": "役割名を対応表で引き、user・assistant・system を日本語の表示名にする", "引数": {"role": "役割名の str。user・assistant・system のいずれか"}, "戻り値": "表示名の str", "エラー": {"TypeError": "role が str でない", "ValueError": "対応表にない役割名"}}
def neo_chat_role_text(role: str) -> str:
    # 型を先に確認する
    if not isinstance(role, str):
        raise TypeError("role は str で指定してください")
    # 対応表にない役割は拒否する
    if role not in _ROLE_LABELS:
        raise ValueError("role は user・assistant・system のいずれかで指定してください")
    return _ROLE_LABELS[role]
