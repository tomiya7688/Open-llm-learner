# 判断: 表示の色は light・dark・system の三語のみ受け付ける。文字列でない値は型違いとして TypeError、文字列でも三語以外は ValueError とする。


# {"責務": "表示の色の指定を日本語の表示語にする", "処理": "light は「明るい」、dark は「暗い」、system は「システムに合わせる」に変換する", "引数": {"theme": "表示の色。\"light\"・\"dark\"・\"system\" のいずれか"}, "戻り値": "表示語の文字列", "エラー": {"TypeError": "theme が str でない", "ValueError": "theme が三語のいずれでもない"}}
def neo_theme_label_text_u8845(theme: str) -> str:
    # 型を先に確認する
    if not isinstance(theme, str):
        raise TypeError("theme は str で指定してください")
    # 三語の対応表で表示語を選ぶ
    labels = {
        "light": "明るい",
        "dark": "暗い",
        "system": "システムに合わせる",
    }
    if theme not in labels:
        raise ValueError("theme は light・dark・system のいずれかで指定してください")
    return labels[theme]
