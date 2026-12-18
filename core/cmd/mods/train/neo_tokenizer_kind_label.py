# 判断: 純粋関数。副作用なし。
# 処理は辞書の引き当てだけで、既知の種類以外は ValueError とする。


# {"責務": "トークナイザの種類を表示用の名前にする", "処理": "bpe・wordpiece・char を「BPE」「WordPiece」「文字単位」に変換する", "引数": {"kind": "トークナイザの種類（str）。bpe・wordpiece・char のいずれか"}, "戻り値": "表示用の名前（str）", "エラー": {"TypeError": "kind が str でない", "ValueError": "kind が既知の種類でない"}}
def tokenizer_kind_label(kind: str) -> str:
    # 型を先に確認する（bool などの非 str は受け付けない）
    if not isinstance(kind, str):
        raise TypeError("kind は str で指定してください")
    # 種類と表示名の対応表（既知以外は ValueError）
    labels = {
        "bpe": "BPE",
        "wordpiece": "WordPiece",
        "char": "文字単位",
    }
    if kind not in labels:
        raise ValueError("kind は bpe・wordpiece・char のいずれかである必要があります")
    return labels[kind]
