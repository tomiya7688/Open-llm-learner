# 判断: 純粋関数。副作用なし。
# 補足: 書き出し名は「名前.形式」とし、形式は gguf・ollama・openai のいずれかに限る。名前の前後の空白は取り除いてから空かを確かめる。

# {"責務":"モデル名と書き出し形式から書き出し名（例: 名前.gguf）を作る","処理":"名前と形式の型を確かめ、名前の前後の空白を取り除いて空でないか確かめ、形式を接尾辞にして連結する","引数":{"name":"モデル名。空でない str","fmt":"書き出し形式。gguf・ollama・openai のいずれかの str"},"戻り値":"「名前.gguf」の形の str","エラー":"name か fmt が str でない時は TypeError、name が空、または fmt が対応外の時は ValueError"}
def neo_model_export_name_text(name: str, fmt: str) -> str:
    # 型を先に確認する
    if not isinstance(name, str) or not isinstance(fmt, str):
        raise TypeError("name と fmt は str で指定してください")

    # 名前の前後の空白を除き、空なら拒否する
    base = name.strip()
    if base == "":
        raise ValueError("name は空でない文字列で指定してください")
    # 対応している形式だけを接尾辞にする
    if fmt not in ("gguf", "ollama", "openai"):
        raise ValueError("fmt は gguf・ollama・openai のいずれかです")
    return f"{base}.{fmt}"
