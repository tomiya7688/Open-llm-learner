# 判断: 長さは前後の空白を含むそのままの文字数で数える。空白のみは空とみなす。型違いは TypeError、空と 80 文字超は ValueError とする。


# {"責務": "モデルカードの見出し行を作る", "処理": "モデル名が空でなく 80 文字以内であることを確かめ、「# 名前」の Markdown 見出しにして返す", "引数": {"name": "モデル名。空でなく 80 文字以内の str"}, "戻り値": "Markdown の見出し一行", "エラー": {"TypeError": "name が str でない", "ValueError": "name が空または空白のみ、または 80 文字を超える"}}
def neo_model_card_title_text_u8833(name: str) -> str:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 空と長すぎる名称を拒否する
    if name.strip() == "":
        raise ValueError("name は空でない必要があります")
    if len(name) > 80:
        raise ValueError("name は 80 文字以内である必要があります")
    return f"# {name}"
