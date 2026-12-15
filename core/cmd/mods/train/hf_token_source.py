# Hugging Face のトークンの取得と伏せ字（U3718）。環境変数 HF_TOKEN だけを読み、ログや例外文に値を出さない。
# {"責務":{"module":"渡された環境変数の対応表から HF_TOKEN を取り出すこと、文字列中のトークンを *** に置き換えること。ネットワークは使わない"},
#  "処理":["token_from_env: HF_TOKEN の値を取り、前後の空白を除く。無い・空なら None","redact: 文字列中のトークンの全出現を *** に置き換える"],
#  "引数":[],"戻り値":[],"副作用":{"なし":"os.environ は読まない。ファイルにも書かない"},
#  "補足":"例外文にはトークンの値も長さも含めない。伏せ字の置換え文字は *** の 3 文字"}

from collections.abc import Mapping

REDACTED = "***"  # 伏せ字に置き換える文字列


# {"責務":{"token_from_env":"渡された対応表（environ）から HF_TOKEN を読み、前後の空白を除いて返す"},
#  "処理":["environ が対応表（Mapping）でなければ ValueError","HF_TOKEN が無い・空白だけなら None を返す","値が文字列でなければ ValueError（値は出さない）"],
#  "引数":{"environ":"環境変数の対応表（例: dict）。os.environ は渡さない限り読まない"},
#  "戻り値":{"result":"トークンの文字列、または None"},
#  "副作用":{"なし":"対応表を書き換えない"},
#  "エラー":{"ValueError":"environ の型、または HF_TOKEN の型が不正な時"},
#  "補足":"トークンの値はどの例外文にも含めない"}
def token_from_env(environ):
    # 対応表でない入力は、読み取りの前に弾く。
    if not isinstance(environ, Mapping):
        raise ValueError("environ は環境変数の対応表（Mapping）で渡してください")
    raw = environ.get("HF_TOKEN")
    # 未設定は None。値の型は文字列だけを受け付ける。
    if raw is None:
        return None
    if not isinstance(raw, str):
        raise ValueError("HF_TOKEN は文字列で設定してください")
    token = raw.strip()
    # 空白だけの値は未設定と同じに扱う。
    if token == "":
        return None
    return token


# {"責務":{"redact":"文字列の中のトークンの全出現を伏せ字（***）に置き換え、ログや表示に値を残さない"},
#  "処理":["text と token の型を検査する","token が空なら、全文字が置き換わるので ValueError","str.replace で全出現を置き換える"],
#  "引数":{"text":"伏せ字にしたい文字列","token":"隠すトークン（空文字は不可）"},
#  "戻り値":{"result":"トークンを *** に置き換えた文字列"},
#  "副作用":{"なし":"引数を書き換えない"},
#  "エラー":{"ValueError":"text が文字列でない時、token が空または文字列でない時"},
#  "補足":"エラー文にはトークンの値を含めない"}
def redact(text, token):
    if not isinstance(text, str):
        raise ValueError("text は文字列で渡してください")
    if not isinstance(token, str) or token == "":
        raise ValueError("token は空でない文字列で渡してください")
    # 全出現を置き換える（前後の空白は token の一部として扱わない）。
    return text.replace(token, REDACTED)
