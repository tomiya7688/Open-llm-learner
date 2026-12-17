# 判断: 名前は大文字小文字を区別せず照合する。前後の空白は取り除かず、そのまま未対応として扱う。空文字も未対応として problems に入れる。未対応は ValueError ではなく problems で返す。name が str でない時は TypeError とする。
ALLOWED_ENCODINGS = ("utf-8", "utf-8-sig", "shift_jis", "cp932")


# {"責務": "エンコーディング名が許可された4種のいずれかかを検査する", "処理": "型を確認し、名前を小文字にして許可リストと照合し、結果を ok と problems にまとめる", "引数": {"name": "エンコーディング名（str。大文字小文字は区別しない）"}, "戻り値": "ok（bool）と problems（list[str]）を持つ dict。許可されていれば problems は空", "エラー": {"TypeError": "name が str でない"}}
def encoding_name_check(name: str) -> dict:
    # 型が違う時は照合できないので、検査結果ではなく例外で知らせる
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 大文字小文字の違いだけは同じ名前として扱う（UTF-8 と utf-8 は同じ意味のため）
    if name.lower() in ALLOWED_ENCODINGS:
        return {"ok": True, "problems": []}
    # 空文字は名前が無いという問題として明示する
    if name == "":
        return {"ok": False, "problems": ["エンコーディング名が空です"]}
    # 未対応の名前は呼び出し側が表示できるよう、元の綴りのまま問題文に入れる
    # 前後の空白は直さず、そのまま未対応として扱う（黙って補正すると誤りを見落とすため）
    allowed_text = "、".join(ALLOWED_ENCODINGS)
    return {"ok": False, "problems": [f"未対応のエンコーディングです: {name}（許可: {allowed_text}）"]}
