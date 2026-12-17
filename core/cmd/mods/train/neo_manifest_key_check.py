# 判断: 必須キーが空リストなら常に ok とする。マニフェストの値は見ず、キーの有無だけを検査する。必須キーの重複は 1 件として扱い、不足は昇順で返す。
# 型違いは検査の前に拒否する。マニフェストが dict でない時や、必須キーに str 以外が混じる時は、比較結果が意味を持たないため TypeError とする


# {"責務": "マニフェストに必須キーがすべて揃っているかを検査する", "処理": "必須キーの集合からマニフェストのキー集合を引き、不足しているキーを昇順に並べる", "引数": {"required_keys": "必須キーの list。要素はすべて str", "manifest": "検査対象のマニフェスト（dict）"}, "戻り値": "{ok: bool, missing: list of str} の辞書", "エラー": {"TypeError": "manifest が dict でない、required_keys が list でない、または required_keys に str 以外の要素がある"}}
def manifest_key_check(required_keys: list, manifest: dict) -> dict:
    # マニフェストの型を確認する。list などを渡すと、キーの有無という意味がなくなるため拒否する
    if not isinstance(manifest, dict):
        raise TypeError("manifest は dict で指定してください")
    # 必須キーは list に限る。tuple や文字列を受けると、要素の並びや一文字ずつの比較で誤判定が起きやすいため
    if not isinstance(required_keys, list):
        raise TypeError("required_keys は list で指定してください")
    for key in required_keys:
        if not isinstance(key, str):
            raise TypeError("required_keys の要素は str で指定してください")
    # 集合の差で不足を求める。必須キーの重複はここで自然に 1 件にまとまる
    missing = sorted(set(required_keys) - set(manifest))
    # 結果は昇順にして、同じ入力なら常に同じ表示になるようにする（テストや比較がしやすいため）
    return {"ok": not missing, "missing": missing}
