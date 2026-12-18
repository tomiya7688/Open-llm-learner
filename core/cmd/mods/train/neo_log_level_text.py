# 判断: ログ段階は小文字の 4 種だけを受け付ける。大文字や別名は受け付けず、未知の値は ValueError とする。型違いは TypeError とする。


# 段階名と表示名の対応（固定の表）
_LEVEL_TEXT = {"debug": "デバッグ", "info": "情報", "warn": "警告", "error": "エラー"}


# {"責務": "ログ段階を日本語の表示名にする", "処理": "level を表の対応で日本語にし、表にない値は ValueError にする", "引数": {"level": "ログ段階。debug / info / warn / error のいずれか"}, "戻り値": "日本語の表示名（str）", "エラー": {"TypeError": "level が str でない", "ValueError": "level が 4 種のいずれでもない"}}
def log_level_text(level: str) -> str:
    # 型を先に確認する
    if not isinstance(level, str):
        raise TypeError("level は str で指定してください")
    # 表にない値は範囲外として扱う
    if level not in _LEVEL_TEXT:
        raise ValueError("level は debug / info / warn / error のいずれかです")
    return _LEVEL_TEXT[level]
