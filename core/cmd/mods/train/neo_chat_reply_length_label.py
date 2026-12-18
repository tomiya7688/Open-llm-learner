# 判断: 純粋関数。副作用なし。
# 返答の長さの内部値を表示名に変換する定数表
_LABELS = {"short": "短い", "normal": "標準", "long": "長い"}


# {"責務":"返答の長さの内部値を表示名に変換する","処理":"short・normal・long を対応する表示名に変える","引数":"value: 返答の長さ（str）","戻り値":"表示名（str）","エラー":"value が str でない場合は TypeError、short・normal・long 以外は ValueError","副作用":"なし"}
def neo_chat_reply_length_label(value):
    # 型の確認（str 以外は拒否）
    if not isinstance(value, str):
        raise TypeError("value は str である必要があります")
    # 許可されていない値は表示名を作れないので拒否
    if value not in _LABELS:
        raise ValueError(f"返答の長さが不正です: {value!r}")
    return _LABELS[value]
