# 判断: 警告が 0 件なら空文字を返す。要素に str 以外が混じる、または list 以外が渡された時は TypeError とし、欠けた警告を黙って捨てない。
# 区切りと接頭辞は表示の仕様として固定し、呼び出し側で作り分けない。
SEPARATOR = " ／ "
PREFIX = "警告: "


# {"責務": "警告文字列のリストを一行の表示用文字列にする", "処理": "型と要素を検査し、0 件は空文字、1 件以上は「警告: A ／ B」の形に連結する", "引数": {"warnings": "警告文字列の list。各要素は str"}, "戻り値": "連結した一行文字列。0 件なら空文字", "エラー": {"TypeError": "warnings が list でない、または要素に str 以外が含まれる"}}
def warning_join_text(warnings: list[str]) -> str:
    # list 以外は拒否する。tuple も含めて受けると、呼び出し側の取り違えを見逃すため
    if not isinstance(warnings, list):
        raise TypeError("warnings は list で指定してください")
    # 連結を始める前に全要素を確認する。途中まで連結してから失敗すると、どの要素が悪いか分かりにくい
    _check_items(warnings)
    # 0 件は表示する警告が無いので、接頭辞だけが残らないように空文字を返す
    if not warnings:
        return ""
    # 1 件以上なら接頭辞を付け、区切り文字で連結する
    return PREFIX + SEPARATOR.join(warnings)


# 内部用: 各要素が str かを先頭から確認し、最初の不正な位置を例外メッセージに含める
def _check_items(warnings: list) -> None:
    for index, item in enumerate(warnings):
        # bool や数値は文字列として表示すると意味が変わるため、str 以外は全て拒否する
        if not isinstance(item, str):
            raise TypeError(f"warnings[{index}] は str で指定してください")
