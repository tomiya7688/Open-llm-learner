# 判断: 空白だけの名前も空として扱う。表示名は前後の空白を整えず、与えられたとおりに使う。
# {"責務": "モデルカードの見出し文字列を作る", "処理": "モデル名が空でないことを確かめ、「モデルカード: 名前」の形の文字列にする", "引数": {"model_name": "モデル名（str, 空でない）"}, "戻り値": "表示用の見出し文字列", "エラー": {"TypeError": "model_name が str でない", "ValueError": "model_name が空または空白だけ"}}
def card_title_text(model_name: str) -> str:
    # 型を先に確認する
    if not isinstance(model_name, str):
        raise TypeError("model_name は str で指定してください")
    # 空または空白だけの名前は見出しにできない
    if model_name.strip() == "":
        raise ValueError("model_name は空でない必要があります")
    return f"モデルカード: {model_name}"
