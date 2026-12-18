# 判断: 純粋関数。副作用なし。

# 形式の記号と表示名の対応表
_LABELS = {"txt": "テキスト", "md": "Markdown", "jsonl": "JSON Lines", "csv": "CSV"}


# {"責務":"データの形式の記号を表示名に変える","処理":"txt・md・jsonl・csv を テキスト・Markdown・JSON Lines・CSV に変換して返す","引数":{"kind":"形式の記号（str: txt・md・jsonl・csv のいずれか）"},"戻り値":"表示名の str","副作用":"なし","エラー":{"TypeError":"kind が str でない","ValueError":"kind が対応表に無い"}}
def neo_data_file_kind_label(kind):
    # 型を先に確認する
    if not isinstance(kind, str):
        raise TypeError("kind は str で指定してください")
    # 対応表に無い記号はエラーにする
    if kind not in _LABELS:
        raise ValueError("kind は txt・md・jsonl・csv のいずれかにしてください")
    return _LABELS[kind]
