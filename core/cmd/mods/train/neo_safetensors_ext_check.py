# 判断: 拡張子は大文字小文字を区別して .safetensors で終わるかだけを見る。規則外は例外にせず problems を返す。


_EXT = ".safetensors"


# {"責務": "ファイル名が safetensors の拡張子で終わるかを確認する", "処理": "str 型を確認し、末尾が .safetensors で終わるかを調べる。終わるなら ok、そうでなければ問題を一件返す", "引数": {"filename": "検査するファイル名（str）"}, "戻り値": "キー ok（bool）と problems（list[str]）を持つ dict。合格時は ok が true で problems は空", "エラー": {"TypeError": "filename が str でない"}}
def safetensors_ext_check(filename: str) -> dict:
    # 型を先に確認する
    if not isinstance(filename, str):
        raise TypeError("filename は str で指定してください")
    # 末尾の拡張子で合否を決める
    if filename.endswith(_EXT):
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["拡張子は .safetensors にしてください"]}
