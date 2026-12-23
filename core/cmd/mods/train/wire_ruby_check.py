"""ふりがな（ルビ）の HTML 化（ruby.to_ruby_html）を、パラメータ辞書から呼び出す薄い配線モジュール（U2001）。

変換は ruby に任せ、ここでは入力の形（dict・キーの有無・型）の検査と呼び出しだけを行う。
標準ライブラリと ruby のみに依存する。
"""

from ruby import to_ruby_html


# 配線された処理の識別名。
OP_NAME = "utility_ruby_op"

# 必須のキー。欠けていれば ValueError にする。
_REQUIRED_KEYS = ("text",)


# {"責務":"パラメータ辞書を受け取り、to_ruby_html の結果を html キーに入れて返す",
#  "処理":["params が dict か確認する","必須キー（text）の有無を検査する","text が文字列かを確かめる","to_ruby_html を呼ぶ","結果を {\"html\": 結果} で返す"],
#  "引数":{"params":"dict。キー text（利用者が書いた本文の文字列）を含む"},
#  "戻り値":"{\"html\": 変換後の HTML 文字列} の dict",
#  "副作用":"なし。params を変更しない",
#  "エラー":{"TypeError":"params が dict でない場合","ValueError":"text が無い場合、または文字列でない場合"}}
def run(params: dict) -> dict:
    # 辞書かどうかを先に確かめる。
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください")

    # 必須キーが揃っているかを確かめる。
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError("params に必要なキーがありません: " + ", ".join(missing))

    # 本文の型を確かめる。空の文字列は空の HTML になる（to_ruby_html の仕様どおり）。
    if not isinstance(params["text"], str):
        raise ValueError("text は文字列で指定してください")

    # 本文を変換し、結果を html に入れて返す。params 自体は書き換えない。
    return {"html": to_ruby_html(params["text"])}
