# 判断: 純粋関数。副作用なし。


# {"責務": "添付の種類を表示名にする", "処理": "image・text・audio をそれぞれ「画像」「テキスト」「音声」に変える", "引数": {"kind": "添付の種類（str: image・text・audio）"}, "戻り値": "表示名（str）", "エラー": {"TypeError": "str 以外", "ValueError": "image・text・audio 以外"}}
def neo_chat_attachment_kind_label(kind: str) -> str:
    # str 以外は種類として扱わず型エラーにする
    if not isinstance(kind, str):
        raise TypeError("kind は str で指定してください")
    labels = {"image": "画像", "text": "テキスト", "audio": "音声"}
    # 対応しない種類は表示名を作れないので値エラーにする
    if kind not in labels:
        raise ValueError("kind は image・text・audio のいずれかにしてください")
    return labels[kind]
