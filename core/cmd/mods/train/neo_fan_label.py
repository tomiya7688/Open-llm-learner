# 判断: 文字列以外は TypeError、文字列だが auto・max・quiet 以外は ValueError とする（表の「他は ValueError」に従う）。
# {"責務": "ファン回転の指定を日本語の表示名にする", "処理": "auto・max・quiet をそれぞれ「自動」「最大」「静音」に変換する", "引数": {"mode": "ファン回転の指定。\"auto\"・\"max\"・\"quiet\" のいずれか"}, "戻り値": "日本語の表示名（自動・最大・静音のいずれか）", "エラー": {"TypeError": "mode が str でない", "ValueError": "mode が auto・max・quiet 以外の文字列"}}
def neo_fan_label(mode: str) -> str:
    # 型を先に確認する
    if not isinstance(mode, str):
        raise TypeError("mode は str で指定してください")
    # 指定の対応表を引く
    labels = {"auto": "自動", "max": "最大", "quiet": "静音"}
    if mode not in labels:
        raise ValueError("mode は auto・max・quiet のいずれかである必要があります")
    return labels[mode]
