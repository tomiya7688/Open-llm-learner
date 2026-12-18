# 判断: 操作の対応表で日本語ラベルを返す。表に無い操作は仕様どおり ValueError、型違いは TypeError とする。
# {"責務": "ボタンの操作名を日本語のラベルにする", "処理": "action を save・cancel・run・stop の対応表で「保存」「取消」「実行」「停止」に変換する", "引数": {"action": "操作名。save・cancel・run・stop のいずれかの str"}, "戻り値": "日本語のボタンラベル（str）", "エラー": {"TypeError": "action が str でない", "ValueError": "action が表に無い"}}
def neo_button_label_text(action: str) -> str:
    # 型を先に確認する
    if not isinstance(action, str):
        raise TypeError("action は str で指定してください")
    # 対応表で日本語ラベルを引く
    labels = {
        "save": "保存",
        "cancel": "取消",
        "run": "実行",
        "stop": "停止",
    }
    if action not in labels:
        raise ValueError("action は save・cancel・run・stop のいずれかである必要があります")
    return labels[action]
