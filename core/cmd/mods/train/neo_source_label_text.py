# 判断: 取得元の種類は小文字の完全一致だけを受け付ける。型違いは TypeError、表に無い種類は ValueError とする。


# {"責務": "取得元の種類を日本語の表示名にする", "処理": "local・hub・upload を「この端末」「公開の取得先」「アップロード」に対応させて返す", "引数": {"kind": "取得元の種類。local・hub・upload のいずれかの str"}, "戻り値": "表示用の日本語の名称", "エラー": {"TypeError": "kind が str でない", "ValueError": "kind が local・hub・upload のどれでもない"}}
def neo_source_label_text(kind: str) -> str:
    # 型を先に確認する
    if not isinstance(kind, str):
        raise TypeError("kind は str で指定してください")
    # 表に対応する表示名を返す
    labels = {
        "local": "この端末",
        "hub": "公開の取得先",
        "upload": "アップロード",
    }
    if kind not in labels:
        raise ValueError("kind は local・hub・upload のいずれかである必要があります")
    return labels[kind]
