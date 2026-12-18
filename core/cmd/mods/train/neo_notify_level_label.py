# 判断: 段階の名前は固定の対応表で引く。表に無い文字列は ValueError、str 以外は TypeError とする。


# {"責務": "通知の段階を日本語の表示名にする", "処理": "level を対応表（info→情報、warn→注意、error→失敗）で引いて表示名を返す", "引数": {"level": "通知の段階（str）。info・warn・error のいずれか"}, "戻り値": "表示名（str）", "エラー": {"TypeError": "level が str でない", "ValueError": "level が info・warn・error のいずれでもない"}}
def neo_notify_level_label(level: str) -> str:
    # 段階と表示名の対応表
    labels = {"info": "情報", "warn": "注意", "error": "失敗"}
    # 型を先に確認する
    if not isinstance(level, str):
        raise TypeError("level は str で指定してください")
    # 対応表に無い段階は弾く
    if level not in labels:
        raise ValueError("level は info・warn・error のいずれかである必要があります")
    return labels[level]
