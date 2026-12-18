# 判断: 電力モードは文字列の eco、balanced、max だけを受け付ける。大文字や前後の空白は別物として ValueError にする。
# 変換表は関数の外に一つだけ持つ。


# 電力モードから日本語の表示名への変換表
_MODE_LABELS = {"eco": "省電力", "balanced": "標準", "max": "最大"}


# {"責務": "電力モードを日本語の表示名にする", "処理": "mode が文字列であることを確かめ、変換表で「省電力」「標準」「最大」のいずれかに変換する", "引数": {"mode": "電力モード。eco、balanced、max のいずれかの文字列"}, "戻り値": "日本語の表示名の文字列", "エラー": {"TypeError": "mode が文字列でない", "ValueError": "mode が eco、balanced、max のどれでもない"}}
def neo_power_mode_text(mode: str) -> str:
    # 型を先に確認する
    if not isinstance(mode, str):
        raise TypeError("mode は文字列で指定してください")
    # 変換表にない値は拒否する
    if mode not in _MODE_LABELS:
        raise ValueError("mode は eco、balanced、max のいずれかで指定してください")
    return _MODE_LABELS[mode]
