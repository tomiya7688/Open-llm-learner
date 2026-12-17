# 判断: 絞り込みの段階は "off" "light" "strong" の 3 種だけを受け付ける。未知の文字列は ValueError、型違いは TypeError とする。


# 段階と表示名の対応表（仕様の表示名をそのまま使う）
_THROTTLE_LABELS = {"off": "絞らない", "light": "軽く絞る", "strong": "強く絞る"}


# {"責務": "絞り込みの段階を日本語の表示名にする", "処理": "level を対応表で引き、「絞らない」「軽く絞る」「強く絞る」のいずれかを返す", "引数": {"level": "絞り込みの段階。\"off\" \"light\" \"strong\" のいずれか（str）"}, "戻り値": "表示用の日本語の文字列", "エラー": {"TypeError": "level が str でない", "ValueError": "level が未知の段階"}}
def neo_throttle_label_text(level: str) -> str:
    # 型を先に確認する
    if not isinstance(level, str):
        raise TypeError("level は str で指定してください")
    # 対応表にない段階は受け付けない
    if level not in _THROTTLE_LABELS:
        raise ValueError("未知の絞り込みの段階です")
    return _THROTTLE_LABELS[level]
