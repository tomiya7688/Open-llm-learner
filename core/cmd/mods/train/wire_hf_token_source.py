"""Hugging Face トークンの取得と伏せ字を、パラメータ辞書から呼び出す薄い配線モジュール。

判定や置換えは hf_token_source.py に任せ、ここでは入力の形の検査と呼び出しだけを行う。
標準ライブラリと hf_token_source のみに依存する。
"""

from hf_token_source import redact, token_from_env


# 配線された処理の識別名。
OP_NAME = "utility_hf_token_source_op"

# 受け付ける mode の一覧。
_MODES = ("env", "redact")


# {"責務":{"run":"パラメータ辞書の mode に応じて、環境変数からのトークン取得、または文字列の伏せ字化を呼び出す"},
#  "処理":["params が dict でなければ TypeError","mode が無い・不明なら ValueError","mode に必要なキーが無ければ ValueError","env: token_from_env(environ) の結果を返す","redact: redact(text, token) の結果を返す"],
#  "引数":{"params":"mode（env か redact）と、そのモードに必要なキーを持つ dict。env は environ、redact は text と token を使う"},
#  "戻り値":{"result":"env のとき {\"token_source\": トークンまたは None}、redact のとき {\"redacted\": 伏せ字化した文字列}"},
#  "副作用":{"なし":"params を書き換えない。環境変数やファイルは読まない（environ は渡された値だけを使う）"},
#  "エラー":{"TypeError":"params が dict でない時","ValueError":"mode が無い・不明な時、必要なキーが無い時、または hf_token_source 側で検査に失敗した時"},
#  "補足":"エラー文にはトークンの値を含めない。hf_token_source の検査をそのまま伝播させる"}
def run(params: dict) -> dict:
    # dict 以外は形が合わないので最初に弾く。
    if not isinstance(params, dict):
        raise TypeError("params は dict で渡してください")
    # mode の有無と値を確かめる。
    if "mode" not in params:
        raise ValueError("params に mode が必要です")
    mode = params["mode"]
    if mode not in _MODES:
        raise ValueError("mode は env か redact で指定してください")
    # env モードは environ だけを要求する。
    if mode == "env":
        if "environ" not in params:
            raise ValueError("env モードには environ が必要です")
        return {"token_source": token_from_env(params["environ"])}
    # redact モードは text と token の両方を要求する。
    for key in ("text", "token"):
        if key not in params:
            raise ValueError("redact モードには " + key + " が必要です")
    return {"redacted": redact(params["text"], params["token"])}
