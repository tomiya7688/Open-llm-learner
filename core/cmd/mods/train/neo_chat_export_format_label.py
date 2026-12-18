# 判断: 純粋関数。副作用なし。
# {"責務":"会話の書き出し形式の記号を、画面に出す表示名に変換する","処理":"fmt の型を確認し、md・txt・json を Markdown・テキスト・JSON の表示名に変換する。他の値は拒否する","引数":{"fmt":"書き出し形式の記号。md・txt・json のどれか"},"戻り値":"表示名の str（Markdown・テキスト・JSON のどれか）","エラー":{"TypeError":"fmt が str でない","ValueError":"fmt が md・txt・json のどれでもない"}}
_EXPORT_FORMAT_LABELS = {
    "md": "Markdown",
    "txt": "テキスト",
    "json": "JSON",
}


def chat_export_format_label(fmt: str) -> str:
    # 型を先に確認する
    if not isinstance(fmt, str):
        raise TypeError("fmt は str で指定してください")
    # 対応表にない形式は推測せずに拒否する
    if fmt not in _EXPORT_FORMAT_LABELS:
        raise ValueError("書き出し形式は md・txt・json のどれかである必要があります")
    return _EXPORT_FORMAT_LABELS[fmt]
