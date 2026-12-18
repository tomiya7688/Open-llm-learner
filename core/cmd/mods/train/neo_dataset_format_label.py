# 判断: 純粋関数。副作用なし。


# {"責務": "データの形式の記号を表示名にする", "処理": "jsonl・txt・csv・md をそれぞれ「JSON Lines」「テキスト」「CSV」「Markdown」に対応させて返す。対応表に無い記号は ValueError", "引数": {"fmt": "データの形式。str で jsonl・txt・csv・md のいずれか"}, "戻り値": "表示名の文字列", "エラー": {"TypeError": "fmt が str でない", "ValueError": "fmt が jsonl・txt・csv・md のいずれでもない"}}
def neo_dataset_format_label(fmt: str) -> str:
    # 型を先に確認する
    if not isinstance(fmt, str):
        raise TypeError("fmt は str で指定してください")
    # 記号と表示名の対応表
    labels = {
        "jsonl": "JSON Lines",
        "txt": "テキスト",
        "csv": "CSV",
        "md": "Markdown",
    }
    # 対応表に無い記号は範囲外として扱う
    if fmt not in labels:
        raise ValueError("fmt は jsonl・txt・csv・md のいずれかです")
    return labels[fmt]
