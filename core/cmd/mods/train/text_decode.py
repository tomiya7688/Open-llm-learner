# 文字コードの判定と復号（U1912）。利用者の古い文書（Shift_JIS・CP932 の .txt）を取り込めるように、UTF-8 を先に、だめなら CP932 で読む。
# {"責務":{"module":"バイト列を UTF-8（BOM の有無を含む）または CP932 で文字列にし、どの文字コードで読めたかを返す"},
#  "副作用":{"ファイル":"なし"},"エラー":{"TypeError":"bytes 以外を渡した時","ValueError":"UTF-8 と CP932 のどちらでも読めない時"}}

# UTF-8 の BOM（EF BB BF）。先頭にあれば取り除いてから UTF-8 として復号する
_UTF8_BOM = b"\xef\xbb\xbf"


# バイト列を文字列にする。UTF-8（BOM 付きを含む）を先に試し、だめなら CP932 を試す。
# {"責務":{"decode_text":"文字コードを推定してバイト列を文字列にする"},
#  "処理":["bytes かどうかを確かめる","UTF-8 で復号を試し、成功したら BOM を除いて返す（encoding は utf-8）","失敗したら CP932 で復号を試し、成功したら encoding を cp932 にして返す","どちらも失敗したら ValueError にする"],
#  "引数":{"data":"復号するバイト列（bytes）"},
#  "戻り値":{"text":"復号した文字列（str）","encoding":"読めた文字コード名（utf-8 または cp932）"},
#  "副作用":{"ファイル":"なし"},
#  "エラー":{"TypeError":"data が bytes でない時","ValueError":"UTF-8 と CP932 のどちらでも読めない時"},
#  "補足":"空のバイト列は UTF-8 として空文字列になる。BOM 付き UTF-8 は BOM を含まない文字列を返す"}
def decode_text(data):
    if not isinstance(data, bytes):
        raise TypeError("data は bytes にしてください")
    # まず UTF-8 を試す。BOM があれば utf-8-sig で取り除く
    if data.startswith(_UTF8_BOM):
        return data[len(_UTF8_BOM):].decode("utf-8"), "utf-8"
    try:
        return data.decode("utf-8"), "utf-8"
    except UnicodeDecodeError:
        pass
    # UTF-8 で読めなければ、日本語の旧来の文字コードである CP932 を試す
    try:
        return data.decode("cp932"), "cp932"
    except UnicodeDecodeError as exc:
        raise ValueError("UTF-8 でも CP932 でも読めません") from exc
