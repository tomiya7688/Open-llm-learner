# 判断: 純粋関数。副作用なし。


# {"責務": "モデルの大きさの区分を日本語の表示名にする", "処理": "tiny・small・medium・large を対応する日本語（極小・小・中・大）に変換する", "引数": {"size_class": "モデルの大きさの識別子（文字列）。tiny・small・medium・large のいずれか"}, "戻り値": "日本語の表示名（文字列）", "エラー": {"TypeError": "size_class が文字列でない", "ValueError": "size_class が tiny・small・medium・large のいずれでもない"}}
def neo_model_size_class_label(size_class: str) -> str:
    # 型を先に確認する
    if not isinstance(size_class, str):
        raise TypeError("size_class は文字列で指定してください")
    # 対応表で日本語に変換する
    labels = {
        "tiny": "極小",
        "small": "小",
        "medium": "中",
        "large": "大",
    }
    if size_class not in labels:
        raise ValueError("size_class は tiny・small・medium・large のいずれかである必要があります")
    return labels[size_class]
