# 判断: 大文字小文字は同一とみなす。空白は除去せず、そのまま比較する。どちらかが空文字なら ValueError（比較の材料がないため）。未指定は引数必須のため TypeError。


# {"責務": "2 つのハッシュ文字列が同じかを判定し、日本語の結果を添える", "処理": "両方が str かを確認し、空文字でないかを検査してから、小文字に揃えて比較する", "引数": {"left": "比較元のハッシュ文字列（str）", "right": "比較先のハッシュ文字列（str）"}, "戻り値": "{\"match\": 一致すれば True, \"text\": 「一致」または「不一致」}", "エラー": {"TypeError": "left または right が str でない", "ValueError": "left または right が空文字"}}
def checksum_match_text(left: str, right: str) -> dict:
    # 型を先に確認する。None を空文字と取り違えないよう、型違いは TypeError で止める
    if not isinstance(left, str) or not isinstance(right, str):
        raise TypeError("left と right は str で指定してください")
    # 空文字は「一致するかどうか」を判定する材料がないため、値の不正として ValueError にする
    # 空文字同士が一致してしまうと、取得失敗を正常な一致と誤認するため特に拒否する
    if left == "" or right == "":
        raise ValueError("left と right は空文字にできません")

    # ハッシュの 16 進表記は大文字と小文字が同じ値を表すため、小文字に揃えて比較する
    # 空白は意味を持つ文字として扱い、除去しない（勝手に直すと誤一致の原因になるため）
    match = left.lower() == right.lower()
    text = "一致" if match else "不一致"
    return {"match": match, "text": text}
