# 判断: 形式は小文字の jsonl・md・txt のみ受け付ける。大文字や前後の空白は別の形式として扱い ValueError にする。型違いは TypeError とする。
# {"責務": "書き出し形式の記号を利用者向けの表示名にする", "処理": "jsonl・md・txt を「JSON Lines」「Markdown」「テキスト」に対応づけて返す", "引数": {"fmt": "書き出し形式の記号。jsonl・md・txt のいずれか"}, "戻り値": "利用者向けの表示名の文字列", "エラー": {"TypeError": "fmt が str でない", "ValueError": "fmt が jsonl・md・txt のどれでもない"}}
def neo_export_format_label(fmt: str) -> str:
    # 型を先に確認する
    if not isinstance(fmt, str):
        raise TypeError("fmt は str で指定してください")
    # 記号と表示名の対応表（仕様表の 3 種類のみ）
    labels = {
        "jsonl": "JSON Lines",
        "md": "Markdown",
        "txt": "テキスト",
    }
    # 対応のない形式は ValueError にする
    if fmt not in labels:
        raise ValueError("書き出し形式が不正です")
    return labels[fmt]
