# コード用の学習データの整形（U3902）。ファイルの拡張子から言語の印を決め、パスと本文の組にする。
# {"責務":{"code_dataset":"コードのファイルを、拡張子の言語の印を付けた学習データの列にする"},
#  "副作用":{"ファイル":"なし（呼び出し元が本文を渡す）"},"エラー":{"ValueError":"引数の型や値が不正な時"}}

# 拡張子から言語の印へ写す表。表にない拡張子は text にする。
LANGUAGE_BY_EXTENSION = {
    ".py": "python",
    ".js": "javascript",
    ".go": "go",
    ".md": "markdown",
}


# パスの拡張子を、小文字の "." 付きで返す。拡張子がなければ空文字列を返す。
# {"責務":{"_extension_of":"パスの最後の要素から拡張子（小文字・. 付き）を取り出す"},
#  "処理":["区切りを / にそろえ、最後の要素を取る","要素に . がなければ空文字列を返す","最後の . より後ろを小文字にして . を付けて返す"],
#  "引数":{"path":"ファイルのパス（str）"},"戻り値":{"ext":"拡張子（str）。なければ空文字列"},
#  "副作用":{"ファイル":"なし"},"エラー":[]}
def _extension_of(path):
    name = path.replace("\\", "/").split("/")[-1]
    if "." not in name:
        return ""
    return "." + name.rsplit(".", 1)[1].lower()


# 1つのファイルの本文が、学習データに使える str か（UTF-8 に変換でき、NUL を含まないか）を確かめる。
# {"責務":{"_check_text":"本文が str で、UTF-8 に変換でき、NUL を含まないことを確かめる"},
#  "処理":["str でなければ ValueError にする","UTF-8 に変換できなければ ValueError にする（不正な代理文字など）","NUL 文字を含めば ValueError にする"],
#  "引数":{"path":"エラー文に使うパス（str）","text":"検査する本文"},
#  "戻り値":[],"副作用":{"ファイル":"なし"},"エラー":{"ValueError":"str でない、UTF-8 にできない、または NUL を含む時"}}
def _check_text(path, text):
    if not isinstance(text, str):
        raise ValueError(f"{path} の text は str にしてください")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        raise ValueError(f"{path} の text は UTF-8 にできる文字列にしてください")
    if "\x00" in text:
        raise ValueError(f"{path} の text には NUL 文字を含めないでください")


# コードのファイルの列を、言語の印付きの学習データの列にする。
# {"責務":{"code_records":"ファイルのパスと本文を、拡張子から決めた言語の印を付けた学習データの列にする"},
#  "処理":["files が list か、各要素が dict かを確かめる","path が空でない str かを確かめる","本文を _check_text で確かめる","拡張子から言語を決め（表にない時は text）、レコードにする"],
#  "引数":{"files":"ファイルの列（list of {\"path\": str, \"text\": str}）"},
#  "戻り値":{"records":"学習データの列（list of {\"language\": str, \"path\": str, \"text\": str}）"},
#  "副作用":{"ファイル":"なし"},"エラー":{"ValueError":"files が list でない、path が空、text が不正な時"}}
def code_records(files):
    if not isinstance(files, list):
        raise ValueError("files は list にしてください")

    records = []
    for f in files:
        if not isinstance(f, dict):
            raise ValueError("files の要素は dict にしてください")
        path = f.get("path")
        text = f.get("text")
        if not isinstance(path, str) or path.strip() == "":
            raise ValueError("path は空でない str にしてください")
        _check_text(path, text)
        # 表にない拡張子は text として扱う
        language = LANGUAGE_BY_EXTENSION.get(_extension_of(path), "text")
        records.append({"language": language, "path": path, "text": text})
    return records
