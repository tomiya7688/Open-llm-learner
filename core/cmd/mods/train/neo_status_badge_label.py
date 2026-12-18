# 判断: 状態の文字列は 5 種類に限り、それ以外の文字列は ValueError とする。文字列以外の値は型違いとして TypeError にする。
# {"責務": "学習の状態を日本語の表示ラベルにする", "処理": "状態の文字列を確認し、対応する「待機」「学習中」「一時停止」「完了」「失敗」のいずれかを返す", "引数": {"state": "状態。idle・running・paused・done・failed のいずれかの str"}, "戻り値": "表示用の日本語ラベル", "エラー": {"TypeError": "state が str でない", "ValueError": "state が 5 種類の状態のいずれでもない"}}
def neo_status_badge_label(state: str) -> str:
    # 状態ごとの表示ラベルの対応表
    labels = {
        "idle": "待機",
        "running": "学習中",
        "paused": "一時停止",
        "done": "完了",
        "failed": "失敗",
    }
    # 型を先に確認する
    if not isinstance(state, str):
        raise TypeError("state は str で指定してください")
    # 対応表にない状態は拒否する
    if state not in labels:
        raise ValueError("state は idle・running・paused・done・failed のいずれかである必要があります")
    return labels[state]
