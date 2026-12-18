# 判断: 純粋関数。副作用なし。

# 書き出し先の表示名の対応表（キーは英小文字の識別子）
_TARGET_LABELS = {
    "ollama": "Ollama",
    "openai": "OpenAI 互換",
    "gguf": "GGUF",
    "strata": "Strata",
}


# {"責務": "書き出し先の識別子を日本語の表示名にする", "処理": "ollama・openai・gguf・strata を対応表で「Ollama」「OpenAI 互換」「GGUF」「Strata」に変換する", "引数": {"target": "書き出し先の識別子（str）。ollama・openai・gguf・strata のいずれか"}, "戻り値": "表示名（str）", "エラー": {"TypeError": "target が str でない", "ValueError": "target が対応表に無い識別子"}}
def neo_export_target_label(target: str) -> str:
    # 型を先に確認する（bool などは str として扱わない）
    if not isinstance(target, str):
        raise TypeError("target は str で指定してください")
    # 対応表に無い識別子は仕様どおり ValueError にする
    if target not in _TARGET_LABELS:
        raise ValueError("target は ollama・openai・gguf・strata のいずれかです")
    return _TARGET_LABELS[target]
