# 判断: 純粋関数。副作用なし。
# 表示用の文字列を組むだけで、名前の文字種は検査しない。


# {"責務": "モデルの名前を「モデル: 名前」の表示用文字列にする", "処理": "name が空でなければ「モデル: 」に続けて name を付けて返す", "引数": {"name": "モデルの名前（str、空でない）"}, "戻り値": "「モデル: 名前」の文字列", "エラー": {"TypeError": "name が str でない", "ValueError": "name が空文字"}}
def neo_model_name_text_u9022(name: str) -> str:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 空文字は表示できないため ValueError にする
    if name == "":
        raise ValueError("name は空でない必要があります")
    return f"モデル: {name}"
