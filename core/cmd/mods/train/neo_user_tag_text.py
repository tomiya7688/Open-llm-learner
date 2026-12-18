# 判断: 表示名は前後の空白を除いてから判定する。空白だけの名前は空と同じく ValueError にする。
# {"責務": "利用者の表示名を「利用者: 名前」の形にする", "処理": "name の前後の空白を除き、空でなければ「利用者: 」を前に付けて返す", "引数": {"name": "利用者の表示名（str）"}, "戻り値": "「利用者: 名前」の形の文字列", "エラー": {"TypeError": "name が str でない", "ValueError": "前後の空白を除いた名前が空"}}
def neo_user_tag_text(name: str) -> str:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 前後の空白を除いてから空を確かめる
    trimmed = name.strip()
    if trimmed == "":
        raise ValueError("name は空にできません")
    return f"利用者: {trimmed}"
