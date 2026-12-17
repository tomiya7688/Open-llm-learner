# コマンド名から入口の名前を決める純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。
# 判断: 既知の名前（plan・eval・resume・methods・check）は対応表で返し、大文字小文字や前後の空白は補正せず、それ以外は未知として ValueError にする

from __future__ import annotations


# 既知のコマンド名から入口の名前への対応表
DISPATCH_TABLE = {
    "plan": "run_plan",
    "eval": "run_eval",
    "resume": "run_resume",
    "methods": "run_methods",
    "check": "run_check",
}


# {"責務":{"dispatch_name":"コマンド名から対応する入口の名前を返す"},
#  "処理":["command が str か確かめ、違えば TypeError にする","対応表に無い名前なら ValueError にする","対応表から入口の名前を返す"],
#  "引数":{"command":"コマンド名（plan・eval・resume・methods・check のどれか）"},
#  "戻り値":{"name":"対応する入口の名前（例: plan なら run_plan）"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"command が str でない時","ValueError":"command が既知のコマンド名でない時"},
#  "補足":["対応表 DISPATCH_TABLE は読み取り専用として扱う"]}
def dispatch_name(command: str) -> str:
    # 型を確かめる（bool や数値など str 以外は受け付けない）
    if not isinstance(command, str):
        raise TypeError("command は str で指定してください")

    # 対応表に無い名前は未知のコマンドとして拒否する
    if command not in DISPATCH_TABLE:
        raise ValueError("未知のコマンドです: " + command)

    # 対応表から入口の名前を返す
    return DISPATCH_TABLE[command]
