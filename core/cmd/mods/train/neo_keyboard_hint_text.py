# 判断: 操作名は空や空白だけの文字列を ValueError にする（表示できる名前がないため）。型違いは TypeError とする。


# {"責務": "操作名からショートカットの案内文を作る", "処理": "name の前後の空白を除いて空でないことを確認し、「ショートカット: 操作名」の形の文字列にする", "引数": {"name": "操作名（str）。空でない文字列"}, "戻り値": "ショートカットの案内文（str）", "エラー": {"TypeError": "name が str でない", "ValueError": "name が空、または空白だけ"}}
def neo_keyboard_hint_text(name: str) -> str:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 空または空白だけの操作名は表示できないので拒否する
    clean = name.strip()
    if clean == "":
        raise ValueError("name は空でない文字列で指定してください")
    return f"ショートカット: {clean}"
