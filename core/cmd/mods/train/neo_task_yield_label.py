# 判断: 純粋関数。副作用なし。


# {"責務": "他の作業への譲り方を日本語の表示名にする", "処理": "none・pause・release を対応する日本語（譲らない・一時停止・資源を解放）に変換する", "引数": {"yield_mode": "譲り方の識別子（文字列）。none・pause・release のいずれか"}, "戻り値": "日本語の表示名（文字列）", "エラー": {"TypeError": "yield_mode が文字列でない", "ValueError": "yield_mode が none・pause・release のいずれでもない"}}
def neo_task_yield_label(yield_mode: str) -> str:
    # 型を先に確認する
    if not isinstance(yield_mode, str):
        raise TypeError("yield_mode は文字列で指定してください")
    # 対応表で日本語に変換する
    labels = {
        "none": "譲らない",
        "pause": "一時停止",
        "release": "資源を解放",
    }
    if yield_mode not in labels:
        raise ValueError("yield_mode は none・pause・release のいずれかである必要があります")
    return labels[yield_mode]
