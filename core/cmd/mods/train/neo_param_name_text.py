# 判断: 最後の「.」より後ろを取り出す。「.」が無ければ名前全体を返す。空文字、および末尾が「.」で取り出す部分が空になる場合は値の問題として ValueError とする。型違い（bool を含む）は TypeError とする。


# {"責務": "パラメータ名から末尾の部分名を取り出す", "処理": "最後の「.」より後ろを返す。「.」が無ければ全体を返す。取り出した部分が空なら ValueError", "引数": {"name": "パラメータ名の str（例: layer.0.weight）"}, "戻り値": "末尾の部分名の str（例: weight）", "エラー": {"TypeError": "name が str でない（bool を含む）", "ValueError": "name が空、または末尾の部分名が空"}}
def neo_param_name_text(name: str) -> str:
    # 型を先に確認する
    if isinstance(name, bool) or not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    if name == "":
        raise ValueError("name は空にできません")
    # 最後の「.」より後ろを取り出す（「.」が無ければ全体になる）
    tail = name.rsplit(".", 1)[-1]
    if tail == "":
        raise ValueError("末尾の部分名が空です")
    return tail
