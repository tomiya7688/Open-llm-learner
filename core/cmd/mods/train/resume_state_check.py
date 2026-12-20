"""学習の一時停止・再開の状態を検査する純粋関数を提供するモジュール。

JSON を読んだ後の dict を受け取り、再開してよいかを判定する。
画面・学習本体からは呼び出さず、単体で検査できる判定だけを持つ。
標準ライブラリのみに依存する。
"""

# 再開状態として受け付ける版番号。
SUPPORTED_VERSION = 1


# check_resume_state
# {
#   "責務": "一時停止・再開の状態 dict を検査し、再開してよいかを判定する。",
#   "処理": "必須キー version・step・arch・checkpoint の有無と型を確認する。version は 1 のみ有効、step は 0 以上の int とする。arch と checkpoint は空でない str とする。問題を見つけたら errors に日本語の文を追加し、1 件でもあれば ok を False にする。bool は int として扱わず不正とする。",
#   "引数": {
#     "state": "JSON を読んだ後の dict。キーは version（int）、step（int）、arch（空でない str）、checkpoint（空でない str）。"
#   },
#   "戻り値": {
#     "ok": "問題が無く再開してよいなら True、それ以外は False。",
#     "errors": "見つかった問題を日本語の短い文で並べた list。問題が無ければ空の list。"
#   },
#   "副作用": "なし。引数の dict を変更しない。",
#   "エラー": "state が dict でない場合は ValueError。それ以外の不正な値は例外にせず errors に入れる。",
#   "補足": "キーの欠落は、そのキーに関する型・値の検査を省いて errors に 1 件だけ入れる。"
# }
def check_resume_state(state: dict) -> dict:
    # 引数の型を先に確かめ、dict 以外は検査せず例外にする。
    if not isinstance(state, dict):
        raise ValueError("state は dict で指定してください")

    errors: list[str] = []

    # version は 1 のみ有効。bool は int の部分型なので除外する。
    if "version" not in state:
        errors.append("version がありません")
    else:
        version = state["version"]
        if isinstance(version, bool) or not isinstance(version, int):
            errors.append("version は整数で指定してください")
        elif version != SUPPORTED_VERSION:
            errors.append(f"version {version} は未対応です（対応は {SUPPORTED_VERSION} のみ）")

    # step は 0 以上の int。bool は不正として扱う。
    if "step" not in state:
        errors.append("step がありません")
    else:
        step = state["step"]
        if isinstance(step, bool) or not isinstance(step, int):
            errors.append("step は整数で指定してください")
        elif step < 0:
            errors.append("step は 0 以上で指定してください")

    # arch と checkpoint は空でない文字列。
    for key in ("arch", "checkpoint"):
        if key not in state:
            errors.append(f"{key} がありません")
            continue
        value = state[key]
        if not isinstance(value, str):
            errors.append(f"{key} は文字列で指定してください")
        elif value == "":
            errors.append(f"{key} は空にできません")

    # 問題が 1 件も無いときだけ再開してよい。
    return {"ok": len(errors) == 0, "errors": errors}
