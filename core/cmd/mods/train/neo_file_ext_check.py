# 判断: 拡張子は最後のドット以降とし、大文字小文字は区別しない。先頭のドットだけの名前（.json）と末尾がドットの名前は拡張子なしとする。対応は .safetensors・.json・.gguf の3種だけで、拡張子なしや空の名前は ok=False と problems で報告する。


# 対応する拡張子の一覧（小文字で比較する）
_ALLOWED_EXTS = frozenset({".safetensors", ".json", ".gguf"})


# {"責務": "_extension_of", "処理": "パス区切りの後ろの名前から最後のドット以降を取り出し、小文字にする", "引数": {"name": "ファイル名またはパス"}, "戻り値": "小文字の拡張子（ドットを含む）。拡張子がなければ空文字", "エラー": {}}
def _extension_of(name: str) -> str:
    # Windows の区切りも考えて、どちらの区切りでも末尾の名前を取る
    base = name.replace("\\", "/").rsplit("/", 1)[-1]
    idx = base.rfind(".")
    # 先頭のドットだけの名前（.json）と末尾がドットの名前は拡張子なしとする
    if idx <= 0 or idx == len(base) - 1:
        return ""
    return base[idx:].lower()


# {"責務": "_check_type", "処理": "str 以外を TypeError にする", "引数": {"name": "検査する値"}, "戻り値": "なし", "エラー": {"TypeError": "str でない"}}
def _check_type(name) -> None:
    # 拡張子を判定できない型は、判定の前に弾く
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")


# {"責務": "_problems_for", "処理": "空の名前・拡張子なし・非対応の順に判定し、該当する理由を1件返す", "引数": {"name": "ファイル名", "ext": "_extension_of で得た小文字の拡張子"}, "戻り値": "問題の説明の list（問題なしなら空）", "エラー": {}}
def _problems_for(name: str, ext: str) -> list:
    # 空の名前は拡張子以前の問題として先に知らせる
    if name.strip() == "":
        return ["ファイル名が空です"]
    if ext == "":
        return ["拡張子がありません（.safetensors・.json・.gguf のいずれかを付けてください）"]
    if ext not in _ALLOWED_EXTS:
        return [f"対応していない拡張子です: {ext}"]
    return []


# {"責務": "ファイル名の拡張子が対応する3種のいずれかかを検査する", "処理": "パス区切り以降の名前から最後のドット以降を拡張子として小文字にし、対応一覧と照合する。拡張子なし・空・非対応は problems に理由を入れる", "引数": {"name": "ファイル名（パスも可）。str を想定する"}, "戻り値": "{\"ok\": 対応していれば True, \"ext\": 小文字の拡張子（なしは空文字）, \"problems\": 問題の説明の list}", "エラー": {"TypeError": "str でない"}}
def file_ext_check(name: str) -> dict:
    # 型が違う値は拡張子の判定に進めないため、先に例外にする
    _check_type(name)
    ext = _extension_of(name)
    problems = _problems_for(name, ext)
    # 対応する拡張子で、問題がなければ ok を True にする
    return {"ok": ext in _ALLOWED_EXTS, "ext": ext, "problems": problems}
