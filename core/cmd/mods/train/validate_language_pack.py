# 判断: 言語パックの必須項目は name・scripts・preprocess・vocab_policy の 4 つとする（設計書 3 節の文字種・前処理・語彙の方針）。
# 判断: name は空でない文字列、scripts は文字列の配列、preprocess は辞書、vocab_policy は空でない文字列とする。
# 判断: 必須項目の欠落は missing、値の型や形が違うものは invalid に入れる。
# 判断: 余分な項目は検査せず無視する。

# 必須項目の順番（戻り値の一覧もこの順に並べる）
REQUIRED_KEYS = ("name", "scripts", "preprocess", "vocab_policy")

# {
#   "責務": {"validate_language_pack": "言語パックの辞書が必須項目を満たすかを検査する"},
#   "処理": ["型を検査する", "必須項目の欠落を集める", "欠落していない項目の型と形を検査する", "欠落と不正の両方が無いかを ok に入れる"],
#   "引数": {"pack": "言語パックの辞書"},
#   "戻り値": {
#     "missing": "欠落している必須項目の名前の一覧",
#     "invalid": "存在するが型や形が正しくない項目の名前の一覧",
#     "ok": "欠落も不正も無い時は真"
#   },
#   "エラー": {"TypeError": "pack が辞書でない"},
#   "補足": ["空の辞書は、全ての必須項目が欠落として返る"]
# }
def validate_language_pack(pack):
    # 辞書以外は検査できないので拒否する
    if not isinstance(pack, dict):
        raise TypeError("pack は辞書である必要があります")
    # 欠落している必須項目
    missing = [key for key in REQUIRED_KEYS if key not in pack]
    invalid = []
    # 存在する項目だけ型と形を見る
    if "name" in pack and not (isinstance(pack["name"], str) and pack["name"] != ""):
        invalid.append("name")
    if "scripts" in pack:
        scripts = pack["scripts"]
        # 文字種の一覧は、文字列だけの配列であること
        if not (isinstance(scripts, list) and all(isinstance(s, str) for s in scripts)):
            invalid.append("scripts")
    if "preprocess" in pack and not isinstance(pack["preprocess"], dict):
        invalid.append("preprocess")
    if "vocab_policy" in pack and not (
        isinstance(pack["vocab_policy"], str) and pack["vocab_policy"] != ""
    ):
        invalid.append("vocab_policy")
    return {"missing": missing, "invalid": invalid, "ok": not missing and not invalid}
