# 判断: 模型名とバージョンは前後の空白を除いてから見出しに入れ、バージョンの形（数字の並び）は検査せず『v』を付けるだけにする
# モデルの見出し『Tomiya モデル 名前 v1.2.3』を作る純粋関数の試験対象。外部への通信・ファイル操作は行わない。
# {"責務":{"module":"モデル名とバージョンから見出し文字列を作る"},
#  "処理":["引数の型が文字列か確かめる","前後の空白を除く","空でないか確かめる","『Tomiya モデル 名前 v版』の形に組み立てる"],
#  "補足":"見出しの作者表記は『Tomiya』で固定する。"}
# 作者表記（見出しの先頭に固定で入れる文字列）
_AUTHOR = "Tomiya"


# {"責務":{"card_title":"モデル名とバージョンから『Tomiya モデル 名前 v1.2.3』の見出しを作る"},
#  "処理":["引数の型が文字列か確かめる","モデル名とバージョンの前後の空白を除く","どちらかが空なら拒否する","見出しの形に組み立てる"],
#  "引数":{"model":"モデル名（例: 名前）","version":"バージョン（例: 1.2.3）"},
#  "戻り値":{"str":"見出し（例: 『Tomiya モデル 名前 v1.2.3』）"},
#  "エラー":"モデル名かバージョンが空（空白のみを含む）の時は ValueError。引数が文字列でない時は TypeError"}
def card_title(model: str, version: str) -> str:
    # 型が違う値は推測せず拒否する
    if not isinstance(model, str) or not isinstance(version, str):
        raise TypeError("model と version は文字列で指定してください")
    # 前後の空白を除いてから空かどうかを確かめる
    model_name = model.strip()
    version_text = version.strip()
    if not model_name or not version_text:
        raise ValueError("model と version は空にできません")
    return f"{_AUTHOR} モデル {model_name} v{version_text}"
