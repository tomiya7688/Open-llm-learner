# 判断: 純粋関数。副作用なし。

# 受け付けるデータの形式の記号
_KINDS = ("txt", "md", "jsonl", "csv")


# {"責務":"データの形式が txt・md・jsonl・csv のいずれかか検査する","処理":"kind が str か確かめ、対応する形式でなければ problems に入れる","引数":{"kind":"形式の記号（str）"},"戻り値":{"ok":"問題がなければ true","problems":"問題の説明の一覧"},"副作用":"なし","エラー":"kind が str でない時は TypeError"}
def neo_data_file_kind_check(kind):
    # 型を先に確認する
    if not isinstance(kind, str):
        raise TypeError("kind は str で指定してください")
    # 範囲外の形式は problems に入れる
    problems = []
    if kind not in _KINDS:
        problems.append("データの形式は txt・md・jsonl・csv のいずれかにしてください")
    return {"ok": not problems, "problems": problems}
