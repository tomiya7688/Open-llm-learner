# 判断: テンプレート名は小文字の完全一致だけを受け付ける。表に無い値は ValueError、str 以外は TypeError とする。


# {"責務": "チャットテンプレート名を日本語の表示名にする", "処理": "chatml・llama・plain の対応を辞書で引いて表示名を返す。対応が無ければ ValueError にする", "引数": {"template": "テンプレート名。chatml・llama・plain のいずれか"}, "戻り値": "表示名（「ChatML」「Llama 形式」「そのまま」のいずれか）", "エラー": {"TypeError": "template が str でない", "ValueError": "template が chatml・llama・plain のいずれでもない"}}
def neo_chat_template_label(template: str) -> str:
    # 型を先に確認する
    if not isinstance(template, str):
        raise TypeError("template は str で指定してください")
    # 仕様どおりの対応表で引く
    labels = {
        "chatml": "ChatML",
        "llama": "Llama 形式",
        "plain": "そのまま",
    }
    if template not in labels:
        raise ValueError("template は chatml・llama・plain のいずれかである必要があります")
    return labels[template]
