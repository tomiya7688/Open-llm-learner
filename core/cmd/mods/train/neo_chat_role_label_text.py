# 判断: 表示名は固定の対応表で決める。未知のコードは既定の表示名に落とさず ValueError にする。

# 内部コードから表示名への固定対応表
_ROLE_LABELS: dict[str, str] = {"user": "あなた", "assistant": "アシスタント", "system": "システム"}


# {"責務": "発話者の内部コードを画面に出す表示名に変える", "処理": "型を確認し、固定の対応表で表示名を引く。表にないコードは ValueError にする", "引数": {"role": "内部コード。user・assistant・system のいずれか"}, "戻り値": "表示名の文字列（あなた・アシスタント・システム）", "エラー": {"TypeError": "role が str でない（bool を含む）", "ValueError": "role が未知のコード（大文字や空文字を含む）"}}
def chat_role_label_text(role: str) -> str:
    # 型を先に確認する（bool などは str ではないため弾かれる）
    if not isinstance(role, str):
        raise TypeError("role は str で指定してください")
    # 対応表にないコードは既定値にせず ValueError にする
    if role not in _ROLE_LABELS:
        raise ValueError(f"未知の発話者コードです: {role}")
    return _ROLE_LABELS[role]
