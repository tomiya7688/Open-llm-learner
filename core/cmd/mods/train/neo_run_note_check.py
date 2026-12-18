# 判断: 純粋関数。副作用なし。

# {"責務": "実行の覚え書きが長すぎないかを確かめる", "処理": "覚え書きの字数が 500 字以下なら ok、超えたら problems に「覚え書きが長すぎる」を入れる", "引数": {"note": "実行の覚え書き（str）"}, "戻り値": "{\"ok\": bool, \"problems\": [str]} の辞書", "エラー": {"TypeError": "note が str でない"}}
def neo_run_note_check(note: str) -> dict:
    # 型を先に確認する
    if not isinstance(note, str):
        raise TypeError("note は str で指定してください")
    # 500 字以下なら問題なし、超えたら問題を 1 件入れる
    if len(note) <= 500:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["覚え書きが長すぎる"]}
