# 判断: 純粋関数。副作用なし。


# {"責務": "速さの設定を日本語の表示名にする", "処理": "eco・balanced・fast を対応する日本語（省資源・標準・最速）に変換する", "引数": {"speed_mode": "速さの設定の識別子（文字列）。eco・balanced・fast のいずれか"}, "戻り値": "日本語の表示名（文字列）", "エラー": {"TypeError": "speed_mode が文字列でない", "ValueError": "speed_mode が eco・balanced・fast のいずれでもない"}}
def neo_speed_mode_label(speed_mode: str) -> str:
    # 型を先に確認する
    if not isinstance(speed_mode, str):
        raise TypeError("speed_mode は文字列で指定してください")
    # 対応表で日本語に変換する
    labels = {
        "eco": "省資源",
        "balanced": "標準",
        "fast": "最速",
    }
    if speed_mode not in labels:
        raise ValueError("speed_mode は eco・balanced・fast のいずれかである必要があります")
    return labels[speed_mode]
