# 判断: 純粋関数。副作用なし。通知の重要さを日本語の表示名にする。


# 重要さと表示名の対応
_LEVEL_LABELS = {"info": "情報", "warn": "注意", "error": "エラー"}


# {"責務": "通知の重要さを日本語の表示名にする", "処理": "str 型を確認する。info・warn・error を「情報」「注意」「エラー」に変える。それ以外の文字列は ValueError にする", "引数": {"level": "重要さ（str。info・warn・error のいずれか）"}, "戻り値": "日本語の表示名（str）", "エラー": {"TypeError": "level が str でない（bool を含む）", "ValueError": "level が info・warn・error 以外"}}
def neo_notice_level_label(level: str) -> str:
    # 型を先に確認する（bool や数値は受け付けない）
    if isinstance(level, bool) or not isinstance(level, str):
        raise TypeError("level は str で指定してください")
    # 対応表にない重要さは表示名を作れないので拒否する
    if level not in _LEVEL_LABELS:
        raise ValueError("level は info・warn・error のいずれかにしてください")
    return _LEVEL_LABELS[level]
