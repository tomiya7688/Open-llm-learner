# 判断: 先頭の「.」は 0 個でも 1 個でも同じ扱い。大文字小文字は区別しない。未知の拡張子・空文字・「.」だけは application/octet-stream。str 以外は TypeError。
# 対応表。gguf と safetensors は重みファイルなので、テキストとして扱わず octet-stream にする。
_MIME_BY_EXT = {
    "json": "application/json",
    "gguf": "application/octet-stream",
    "safetensors": "application/octet-stream",
    "txt": "text/plain",
    "md": "text/markdown",
    "csv": "text/csv",
    "png": "image/png",
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
}

# 対応表に無い時の既定値。どの種別か分からないものは、中身を解釈させないバイナリ扱いにする。
_DEFAULT_MIME = "application/octet-stream"


# {"責務": "拡張子から MIME 種別を返す", "処理": "先頭の . を 1 個だけ外し、小文字にしてから対応表を引く。無ければ既定値を返す", "引数": {"ext": "拡張子。先頭の . は有っても無くてもよい（例 .json や json）"}, "戻り値": "MIME 種別の文字列", "エラー": {"TypeError": "ext が str でない"}}
def mime_type_for_extension(ext: str) -> str:
    # 型を先に確認する。bytes を文字列の . と比べて誤判定しないため
    if not isinstance(ext, str):
        raise TypeError("ext は str で指定してください")
    # 先頭の . は 1 個だけ外す。「..json」のような二重の . は外さず、未知の拡張子として既定値に落とす
    name = ext[1:] if ext.startswith(".") else ext
    # 大文字小文字を区別しないため、比較の前に小文字にする（.JSON と .json を同じ扱いにする）
    return _MIME_BY_EXT.get(name.lower(), _DEFAULT_MIME)
