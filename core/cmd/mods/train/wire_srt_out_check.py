"""字幕の区間の一覧を SRT の文字列にする（srt_out.to_srt）を、パラメータ辞書から呼び出す薄い配線モジュール（U2003）。

区間の時刻と本文の検査は srt_out に任せ、ここでは入力の形（dict・キーの有無・型）の検査と呼び出しだけを行う。
標準ライブラリと srt_out のみに依存する。
"""

from srt_out import to_srt


# 配線された処理の識別名。
OP_NAME = "utility_srt_out_op"

# 必須のキー。欠けていれば ValueError にする。
_REQUIRED_KEYS = ("cues",)


# {"責務":"パラメータ辞書を受け取り、to_srt の結果を srt キーに入れて返す",
#  "処理":["params が dict か確認する","必須キー（cues）の有無を検査する","cues が list かを確かめる","to_srt を params の値で呼ぶ","結果を {\"srt\": 結果} で返す"],
#  "引数":{"params":"dict。キー cues（{start, end, text} の list。start と end は秒）を含む"},
#  "戻り値":"{\"srt\": SRT の文字列} の dict。cues が空なら空の文字列",
#  "副作用":"なし。params を変更しない",
#  "エラー":{"TypeError":"params が dict でない場合","ValueError":"cues が無い場合、list でない場合。区間の時刻や本文の不正は to_srt の ValueError をそのまま伝える"}}
def run(params: dict) -> dict:
    # 辞書かどうかを先に確かめる。
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください")

    # 必須キーが揃っているかを確かめる。
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError("params に必要なキーがありません: " + ", ".join(missing))

    # 区間の一覧の型を確かめる。中身の検査は to_srt に任せる。
    if not isinstance(params["cues"], list):
        raise ValueError("cues は list（start・end・text を持つ区間）で指定してください")

    # cues の値をそのまま渡し、結果を srt に入れて返す。params 自体は書き換えない。
    return {"srt": to_srt(params["cues"])}
