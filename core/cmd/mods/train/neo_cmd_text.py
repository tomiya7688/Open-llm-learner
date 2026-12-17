# コマンドの結果の辞書を、「成功: message」または「失敗: message」の一行の文字列にする純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。
# 判断: ok が bool でなければ ValueError、message が str でなければ TypeError、message に改行があれば ValueError にする（一行を保つため）
# 判断: 仕様に無いキーは無視する

from __future__ import annotations


# {"責務":"コマンドの結果の辞書を、成功か失敗かを示す一行の文字列にする",
#  "処理":["result が辞書か確かめる","ok が無い時と bool でない時は ValueError にする","message が無い時は ValueError、str でない時は TypeError にする","message に改行があれば ValueError にする","ok に応じて「成功: 」か「失敗: 」を前に付ける"],
#  "引数":{"result":"キー ok（bool）と message（str）を持つ辞書"},
#  "戻り値":{"line":"「成功: message」または「失敗: message」の一行の str"},
#  "副作用":"なし（引数の result は変えない）",
#  "エラー":{"TypeError":"result が辞書でない時、または message が str でない時","ValueError":"ok が無い時、ok が bool でない時、message が無い時、または message に改行がある時"},
#  "補足":["message が空文字でも「成功: 」か「失敗: 」の行を返す"]}
def command_line(result: dict) -> str:
    # 結果は辞書で受け取る
    if not isinstance(result, dict):
        raise TypeError("result は dict で指定してください")

    # 成否は bool で必ず与えられている必要がある
    if "ok" not in result:
        raise ValueError("result に ok がありません")
    ok = result["ok"]
    if not isinstance(ok, bool):
        raise ValueError("ok は bool で指定してください")

    # 本文は str で、一行でなければならない
    if "message" not in result:
        raise ValueError("result に message がありません")
    message = result["message"]
    if not isinstance(message, str):
        raise TypeError("message は str で指定してください")
    if "\n" in message or "\r" in message:
        raise ValueError("message は一行で指定してください")

    # 成否に応じた見出しを前に付ける
    prefix = "成功: " if ok else "失敗: "
    return prefix + message
