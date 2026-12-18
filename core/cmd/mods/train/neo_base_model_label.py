# 判断: 前後の空白を除いたあとに空になる名前は ValueError にする。表示は「ベースモデル: 名前」の一行に固定する。


# {"責務": "ベースモデル名を表示用の一行にする", "処理": "name が str か確認し、前後の空白を除いて空でなければ「ベースモデル: 名前」の形で返す", "引数": {"name": "ベースモデル名。空でない str（前後の空白は除く）"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "name が str でない", "ValueError": "前後の空白を除くと空になる"}}
def neo_base_model_label(name: str) -> str:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 前後の空白を除いてから空かを確認する
    stripped = name.strip()
    if stripped == "":
        raise ValueError("name は空にできません")
    return f"ベースモデル: {stripped}"
