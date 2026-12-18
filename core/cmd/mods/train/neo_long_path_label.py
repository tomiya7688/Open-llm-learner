# 判断: 40 文字以下はそのまま返す。超えたら先頭 10 字・「…」・末尾 25 字に縮める。空文字と空白のみは ValueError、型違い（bool を含む）は TypeError とする。
# {"責務": "長いパスを画面に収まる表示用の一行にする", "処理": "40 文字以下はそのまま返し、超えたら先頭 10 字＋「…」＋末尾 25 字にする", "引数": {"path": "表示するパス（str）。空でない文字列"}, "戻り値": "表示用の文字列", "エラー": {"TypeError": "path が str でない（bool を含む）", "ValueError": "path が空文字、または空白のみ"}}
def neo_long_path_label(path: str) -> str:
    # 型を先に確認する（bool は str ではないが念のため明示的に拒否する）
    if isinstance(path, bool) or not isinstance(path, str):
        raise TypeError("path は str で指定してください")
    # 空の入力は表示できないため拒否する
    if path.strip() == "":
        raise ValueError("path は空でない文字列である必要があります")
    # 40 文字以下はそのまま表示する
    if len(path) <= 40:
        return path
    # 先頭 10 字・「…」・末尾 25 字の形に縮める
    return path[:10] + "…" + path[-25:]
