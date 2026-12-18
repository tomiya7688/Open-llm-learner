# 判断: 役割は system・user・assistant の 3 種だけを受け付ける。大文字小文字は区別し、他の文字列は ValueError、str 以外は TypeError とする。


# {"責務": "メッセージの役割を日本語の表示名にする", "処理": "role が system・user・assistant のいずれかなら対応する表示名（システム・利用者・モデル）を返す", "引数": {"role": "役割を表す str。system・user・assistant のいずれか"}, "戻り値": "表示用の日本語の役割名", "エラー": {"TypeError": "role が str でない", "ValueError": "role が 3 種のどれでもない"}}
def neo_message_role_label(role: str) -> str:
    # 型を先に確認する
    if not isinstance(role, str):
        raise TypeError("role は str で指定してください")
    # 役割の対応表で表示名を引く
    labels = {
        "system": "システム",
        "user": "利用者",
        "assistant": "モデル",
    }
    if role not in labels:
        raise ValueError("role は system・user・assistant のいずれかにしてください")
    return labels[role]
