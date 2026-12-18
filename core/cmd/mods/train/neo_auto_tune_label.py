# 判断: 自動調整の段階は off・light・full の三つだけを許す。表記の揺れや大文字は受け付けず ValueError とする。


# {"責務": "自動調整の段階を利用者向けの表示名にする", "処理": "段階が off・light・full のいずれかなら対応する日本語の表示名を返し、それ以外は ValueError にする", "引数": {"mode": "自動調整の段階（str）。off・light・full のいずれか"}, "戻り値": "表示名（str）。off は「手動」、light は「軽い自動調整」、full は「全自動調整」", "エラー": {"TypeError": "mode が str でない", "ValueError": "mode が off・light・full のいずれでもない"}}
def neo_auto_tune_label(mode: str) -> str:
    # 型を先に確認する
    if not isinstance(mode, str):
        raise TypeError("mode は str で指定してください")
    # 段階ごとの表示名を引く
    labels = {
        "off": "手動",
        "light": "軽い自動調整",
        "full": "全自動調整",
    }
    if mode not in labels:
        raise ValueError("mode は off・light・full のいずれかで指定してください")
    return labels[mode]
