# 判断: 言語は python・shell・js の三つだけを受け付ける。大文字小文字は区別し、他の文字列は ValueError とする。型違いは TypeError とする。
# {"責務": "スクリプト言語を日本語の表示名にする", "処理": "lang を対応表で「Python」「シェル」「JavaScript」に変換する", "引数": {"lang": "スクリプト言語（str）。python・shell・js のいずれか"}, "戻り値": "表示用の名前（str）", "エラー": {"TypeError": "lang が str でない", "ValueError": "lang が python・shell・js のいずれでもない"}, "副作用": "なし"}
def neo_script_lang_label(lang: str) -> str:
    # 型を先に確認する
    if not isinstance(lang, str):
        raise TypeError("lang は str で指定してください")
    # 言語の対応表（python・shell・js 以外は受け付けない）
    labels = {"python": "Python", "shell": "シェル", "js": "JavaScript"}
    if lang not in labels:
        raise ValueError("lang は python・shell・js のいずれかである必要があります")
    return labels[lang]
