# 判断: エラー種別の対応表で日本語ラベルを返す。表に無い種別は仕様どおり ValueError、型違いは TypeError とする。
# {"責務": "エラー種別を利用者向けの日本語ラベルにする", "処理": "kind を not_found・permission・network・memory の対応表で「見つからない」「権限がない」「通信できない」「メモリ不足」に変換する", "引数": {"kind": "エラー種別。not_found・permission・network・memory のいずれかの str"}, "戻り値": "日本語のエラーラベル（str）", "エラー": {"TypeError": "kind が str でない", "ValueError": "kind が表に無い"}}
def neo_error_label_text(kind: str) -> str:
    # 型を先に確認する
    if not isinstance(kind, str):
        raise TypeError("kind は str で指定してください")
    # 対応表で日本語ラベルを引く
    labels = {
        "not_found": "見つからない",
        "permission": "権限がない",
        "network": "通信できない",
        "memory": "メモリ不足",
    }
    if kind not in labels:
        raise ValueError("kind は not_found・permission・network・memory のいずれかである必要があります")
    return labels[kind]
