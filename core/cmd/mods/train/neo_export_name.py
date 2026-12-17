# 判断: 英数字は ASCII の A-Z・a-z・0-9 だけとし、空文字の model や version は置き換え後も空のままなので ValueError、非 str は TypeError にする。
# モデル名とバージョンを「名前-バージョン」の安全なファイル名にする純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。

import re

# 安全な文字（ASCII の英数字・「-」・「_」・「.」）以外に一致する正規表現
# 補足: 区切りの「-」はこの後に付けるので、ここでは含めても含めなくても結果は同じ
_UNSAFE_CHARS = re.compile(r"[^A-Za-z0-9._-]")


# {"責務":{"export_filename":"モデル名とバージョンを、安全な文字だけの「名前-バージョン」のファイル名にする"},
#  "処理":["model と version が str か確かめ、違えば TypeError にする","どちらかが空文字なら ValueError にする","それぞれの文字列で、英数字・「-」・「_」・「.」以外の文字を「_」に置き換える","置き換えた model と version を「-」一つで連結する"],
#  "引数":{"model":"モデル名（str、空でない）","version":"バージョン（str、空でない）"},
#  "戻り値":"「名前-バージョン」の形の安全なファイル名の str",
#  "副作用":"なし",
#  "エラー":{"TypeError":"model または version が str でない時","ValueError":"model または version が空文字の時"},
#  "補足":["置き換えは 1 文字ずつ行うので、入力の長さは変わらない","「.」は許可するので、「..」のような名前は作らない（区切りの「-」が必ず入る）"]}
def export_filename(model: str, version: str) -> str:
    # 両方とも str でなければ型の誤りなので拒否する
    if not isinstance(model, str) or not isinstance(version, str):
        raise TypeError("model と version は str で指定してください")
    # 空の入力は置き換えても空のままなので、ファイル名の部分として拒否する
    if model == "" or version == "":
        raise ValueError("model と version は空にできません")

    # 安全でない文字を「_」に置き換える
    safe_model = _UNSAFE_CHARS.sub("_", model)
    safe_version = _UNSAFE_CHARS.sub("_", version)
    # 区切りの「-」を一つだけ入れて連結する
    return f"{safe_model}-{safe_version}"
