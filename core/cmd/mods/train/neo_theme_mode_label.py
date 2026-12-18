# 判断: 純粋関数。副作用なし。
# 配色の内部名と表示名の対応
_LABELS = {"light": "明るい", "dark": "暗い", "system": "システムに合わせる"}


# {"責務":"配色の内部名を、画面に出す表示名にする","処理":"型を確かめ、light・dark・system の表示名を対応表から引く","引数":"mode: 配色（str、light・dark・system のどれか）","戻り値":"表示名（str）。light は「明るい」、dark は「暗い」、system は「システムに合わせる」","エラー":"mode が str でない時は TypeError。対応表に無い値の時は ValueError"}
def neo_theme_mode_label(mode):
    # 文字列以外は拒否する
    if not isinstance(mode, str):
        raise TypeError("mode は str で指定してください")
    # 対応表に無い配色は推測せずに拒否する（大文字小文字も区別する）
    if mode not in _LABELS:
        raise ValueError("mode は light・dark・system のどれかで指定してください")
    return _LABELS[mode]
