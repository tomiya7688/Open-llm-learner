# 判断: 純粋関数。副作用なし。

# 解放の理由と文言の対応（仕様表の 3 種類）
_REASON_LABELS = {
    "idle": "しばらく使っていない",
    "memory": "メモリ不足",
    "manual": "手動",
}


# {"責務":"解放の理由を人が読む文言にする","処理":"型を確かめ、idle・memory・manual を対応する文言にする。それ以外は拒否する","引数":"reason: 解放の理由（str。idle・memory・manual のいずれか）","戻り値":"文言（str）","エラー":"str 以外は TypeError、対応表に無い文字列は ValueError"}
def neo_chat_unload_reason_label(reason: str) -> str:
    # 理由は文字列で与える仕様なので、それ以外の型は型エラーにする
    if not isinstance(reason, str):
        raise TypeError("reason は str で指定してください")
    # 表に無い理由は推測せずに拒否する
    if reason not in _REASON_LABELS:
        raise ValueError("reason は idle・memory・manual のいずれかで指定してください")
    return _REASON_LABELS[reason]
