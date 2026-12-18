# 判断: 優先度は high・normal・low の三種のみ受け付ける。大文字や空白つきは別の値とみなし ValueError にする。型違いは TypeError とする。


# 優先度の英語表記と日本語表記の対応
PRIORITY_LABELS = {"high": "優先", "normal": "通常", "low": "低"}


# {"責務": "優先度の英語表記を日本語の表示名にする", "処理": "level が str であることを確認し、high・normal・low を「優先」「通常」「低」に変換する。それ以外は ValueError", "引数": {"level": "優先度。high・normal・low のいずれかの str"}, "戻り値": "日本語の表示名（優先・通常・低のいずれか）", "エラー": {"TypeError": "level が str でない", "ValueError": "level が high・normal・low のいずれでもない"}}
def priority_label_text(level: str) -> str:
    # 型を先に確認する
    if not isinstance(level, str):
        raise TypeError("level は str で指定してください")
    # 対応表に無い値は受け付けない（大文字化や空白の除去はしない）
    if level not in PRIORITY_LABELS:
        raise ValueError("level は high・normal・low のいずれかにしてください")
    return PRIORITY_LABELS[level]
