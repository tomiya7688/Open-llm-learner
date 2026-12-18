# 判断: 純粋関数。副作用なし。表示の速さの識別子を日本語の表示名にする。


# 表示の速さの識別子と表示名の対応
_SPEED_LABELS = {
    "instant": "即時",
    "smooth": "なめらか",
    "slow": "ゆっくり",
}


# {"責務": "文章の表示の速さの識別子を表示名にする", "処理": "str 型を確認し、instant・smooth・slow を「即時」「なめらか」「ゆっくり」に変換する。他の文字列は ValueError", "引数": {"mode": "表示の速さの識別子（str。instant・smooth・slow のどれか）"}, "戻り値": "表示名（str）", "エラー": {"TypeError": "mode が str でない", "ValueError": "mode が 3 種のどれでもない"}}
def neo_chat_stream_speed_mode_label(mode: str) -> str:
    # 型を先に確認する
    if not isinstance(mode, str):
        raise TypeError("mode は str で指定してください")
    if mode not in _SPEED_LABELS:
        raise ValueError("mode は instant・smooth・slow のどれかで指定してください")
    return _SPEED_LABELS[mode]
