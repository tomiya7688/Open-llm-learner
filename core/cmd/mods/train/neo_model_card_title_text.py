# 判断: モデル名は前後の空白を除いて使い、空白だけの名前は表示できないため ValueError にする。型違いは TypeError とする。


# {"責務": "モデル名からモデルカードの見出し一行を作る", "処理": "name の型を確認し、前後の空白を除いた結果が空なら ValueError、そうでなければ「モデルカード: 名前」を返す", "引数": {"name": "モデル名。str"}, "戻り値": "「モデルカード: 名前」の形式の文字列", "エラー": {"TypeError": "name が str でない", "ValueError": "前後の空白を除いたモデル名が空"}, "補足": "名前の中身は変換せず、前後の空白のみ取り除く"}
def neo_model_card_title_text(name: str) -> str:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 前後の空白を取り除いて空かを確認する
    stripped = name.strip()
    if stripped == "":
        raise ValueError("モデル名が空です")
    # 見出しの形に整えて返す
    return f"モデルカード: {stripped}"
