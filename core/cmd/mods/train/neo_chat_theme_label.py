# 判断: 純粋関数。副作用なし。
# 画面の配色の内部値を表示名に変換する定数表
_LABELS = {"light": "ライト", "dark": "ダーク", "system": "システム"}


# {"責務":"画面の配色の内部値を表示名に変換する","処理":"light・dark・system を対応する表示名に変える","引数":"value: 画面の配色（str: light・dark・system）","戻り値":"表示名（str）","エラー":"value が str でない場合は TypeError、light・dark・system 以外は ValueError","副作用":"なし"}
def neo_chat_theme_label(value):
    # 型の確認（str 以外は拒否）
    if not isinstance(value, str):
        raise TypeError("value は str である必要があります")
    # 許可されていない値は表示名を作れないので拒否
    if value not in _LABELS:
        raise ValueError(f"画面の配色が不正です: {value!r}")
    return _LABELS[value]
