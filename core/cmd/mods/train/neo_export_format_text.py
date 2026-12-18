# 判断: 形式名は大文字小文字を区別して完全一致で照合する。未知の形式は表示名を推測せず ValueError にする。
# {"責務": "書き出し形式の内部名を表示名にする", "処理": "gguf、safetensors、ollama をそれぞれ「GGUF」「SafeTensors」「Ollama 登録」に変換し、それ以外は ValueError にする", "引数": {"fmt": "形式名。gguf、safetensors、ollama のいずれか"}, "戻り値": "表示名の文字列", "エラー": {"TypeError": "fmt が str でない", "ValueError": "fmt が対応していない形式名"}}
def neo_export_format_text(fmt: str) -> str:
    # 型を先に確認する
    if not isinstance(fmt, str):
        raise TypeError("fmt は str で指定してください")
    # 対応表で完全一致を照合する
    names = {
        "gguf": "GGUF",
        "safetensors": "SafeTensors",
        "ollama": "Ollama 登録",
    }
    if fmt not in names:
        raise ValueError(f"未対応の形式です: {fmt}")
    return names[fmt]
