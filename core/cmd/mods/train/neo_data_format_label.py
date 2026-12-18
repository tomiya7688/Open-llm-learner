# 判断: 純粋関数。副作用なし。

# 形式の記号と表示名の対応表
_LABELS = {"jsonl": "JSON Lines", "csv": "CSV", "txt": "テキスト", "md": "Markdown"}


# {"責務": "データの形式の記号を表示名にする", "処理": "jsonl・csv・txt・md を JSON Lines・CSV・テキスト・Markdown に変換して返す", "引数": {"fmt": "形式の記号の文字列（jsonl・csv・txt・md のいずれか）"}, "戻り値": "表示名の文字列", "エラー": {"TypeError": "fmt が str でない", "ValueError": "fmt が対応表に無い記号"}}
def neo_data_format_label(fmt: str) -> str:
    # 型を先に確認する
    if not isinstance(fmt, str):
        raise TypeError("fmt は str で指定してください")
    # 対応表に無い記号はエラーにする
    if fmt not in _LABELS:
        raise ValueError("fmt は jsonl・csv・txt・md のいずれかにしてください")
    return _LABELS[fmt]
