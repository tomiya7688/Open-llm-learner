# Neo の署名の文字列（"layers=…;dim=…;heads=…;head_dim=…;vocab=…"）を、キーと値の dict に解析する純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: 区切り ";" が1つも無い時は、署名の形式が違うとして ValueError にする
# 判断: キー名は固定せず、区切り・"="・空の値・キーの重複だけを確かめる（固定キーの確認は呼び出し側で行う）
# 判断: 値に "=" が含まれる時は、最初の "=" でキーと分け、残りをそのまま値として保つ


# {"責務":{"_split_part":"区切りで分けた1つの部分を、キーと値の2つに分ける"},
#  "処理":["'=' が無ければ ValueError にする","最初の '=' で分け、キーと値にする","キーが空白のみなら ValueError にする","値が空白のみなら ValueError にする","キーと値を返す"],
#  "引数":{"part":"区切りで分けた1つの文字列（例: dim=64）"},
#  "戻り値":{"tuple":"(キー, 値) の2つ組。前後の空白は取らず、そのまま返す"},
#  "副作用":"なし",
#  "エラー":{"ValueError":"'=' が無い、キーが空、または値が空の時"},
#  "補足":["値の中の '=' はそのまま値として残す"]}
def _split_part(part: str):
    # '=' が無い部分は キー=値 の形式ではない
    if "=" not in part:
        raise ValueError("'=' の無い部分があります: " + part)

    # 最初の '=' で分ける（値の中の '=' は残す）
    key, value = part.split("=", 1)

    # キーと値は空でない必要がある
    if key.strip() == "":
        raise ValueError("キーが空の部分があります: " + part)
    if value.strip() == "":
        raise ValueError("値が空のキーがあります: " + key)

    return key, value


# {"責務":{"parse_signature":"署名の文字列を、挿入の順を保ったキーと値の dict に解析する"},
#  "処理":["sig が str か確かめ、違えば TypeError にする","';' が無ければ ValueError にする","';' で分け、各部分を _split_part でキーと値にする","キーが既に出ていれば重複として ValueError にする","キーと値（値は str のまま）を dict に入れて返す"],
#  "引数":{"sig":"署名の文字列（例: layers=attn,mlp;dim=64;heads=4;head_dim=16;vocab=1000）"},
#  "戻り値":{"result":"キーと値の dict。挿入の順は署名の並びと同じ。値は全て str"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"sig が str でない時","ValueError":"';' が無い、部分が空、キーが重複、キーか値が空の時"},
#  "補足":["キーの名前は検査しない。固定キーの確認は呼び出し側で行う"]}
def parse_signature(sig: str) -> dict:
    # 署名は文字列でなければならない
    if not isinstance(sig, str):
        raise TypeError("sig は文字列で指定してください")

    # 区切りが無ければ形式が違う
    if ";" not in sig:
        raise ValueError("署名に区切り ';' がありません")

    result = {}
    for part in sig.split(";"):
        key, value = _split_part(part)

        # 同じキーが2回あると値が一意に決まらないので弾く
        if key in result:
            raise ValueError("キーが重複しています: " + key)
        result[key] = value
    return result
