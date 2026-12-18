# 判断: テーマ名の表示は light・dark・system の三つだけを受け付ける。他の文字列は勝手に既定値にせず ValueError にする。

# 表示名の対応表（テーマ名 → 日本語の表示名）
_THEME_LABELS = {
    "light": "明るい",
    "dark": "暗い",
    "system": "システム設定",
}

# {"責務": "テーマ名を日本語の表示名にする", "処理": "light・dark・system を「明るい」「暗い」「システム設定」に対応させる", "引数": {"theme": "テーマ名。light・dark・system のいずれかの str"}, "戻り値": "日本語の表示名の str", "エラー": {"TypeError": "theme が str でない", "ValueError": "theme が light・dark・system のいずれでもない"}}
def neo_theme_label_text(theme: str) -> str:
    # 型を先に確認する
    if not isinstance(theme, str):
        raise TypeError("theme は str で指定してください")
    # 対応表にないテーマ名は受け付けない
    if theme not in _THEME_LABELS:
        raise ValueError("theme は light・dark・system のいずれかにしてください")
    return _THEME_LABELS[theme]
