# 判断: 内部コードは四種類に固定する。未知のコードは既定の名前に置き換えず ValueError で止め、誤った表示を出さないようにする。
STOP_LABELS = {
    "stop": "完了",
    "length": "長さの上限",
    "error": "エラー",
    "user": "ユーザーが停止",
}  # 停止理由の内部コードと日本語表示名の対応表


# {"責務": "停止理由の内部コードを日本語の表示名にする", "処理": "コードが文字列か確認し、対応表から表示名を引く", "引数": {"code": "停止理由の内部コード。stop・length・error・user のいずれか"}, "戻り値": "日本語の表示名の文字列", "エラー": {"TypeError": "code が文字列でない", "ValueError": "code が対応表にない未知のコード"}}
def stop_label_text(code: str) -> str:
    # 型を先に確認する
    if not isinstance(code, str):
        raise TypeError("code は文字列で指定してください")
    # 対応表にないコードは表示名を推測せず拒否する
    if code not in STOP_LABELS:
        raise ValueError("未知の停止理由コードです")
    return STOP_LABELS[code]
