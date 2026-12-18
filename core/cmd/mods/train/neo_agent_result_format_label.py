# 判断: 純粋関数。副作用なし。
"""結果の形式の識別子を表示名に変える純粋関数。"""

# 結果の形式と表示名の対応（表示名は本モジュールで定めた値）
_LABELS = {
    "text": "テキスト",
    "json": "JSON",
    "list": "リスト",
}


# {"責務":"結果の形式の識別子を表示名に変える","処理":"text・json・list を対応する表示名（テキスト・JSON・リスト）に変換する","引数":"fmt（str、text・json・list のいずれか）","戻り値":"表示名の str","エラー":"str 以外は TypeError、text・json・list 以外は ValueError"}
def neo_agent_result_format_label(fmt):
    # 型違いを先に拒否する
    if not isinstance(fmt, str):
        raise TypeError("fmt は str である必要があります")
    if fmt not in _LABELS:
        raise ValueError(f"未知の結果の形式です: {fmt}")
    return _LABELS[fmt]
