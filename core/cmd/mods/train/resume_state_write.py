"""学習の一時停止時に、再開用の状態を状態ファイルへ原子的に書く関数を提供するモジュール。

書く前に resume_state_check の check_resume_state で検査し、不正な状態は書かない。
保存は atomic_io の atomic_write_json（一時ファイルへ書いてから置き換え）を使い、
途中で失敗しても元の状態ファイルを壊さない。
標準ライブラリと同じフォルダの atomic_io・resume_state_check のみに依存する。
"""

from atomic_io import atomic_write_json
from resume_state_check import check_resume_state


# write_resume_state
# {
#   "責務": "学習の再開状態（version・step・arch・checkpoint）を検査してから、状態ファイルへ原子的に書く。",
#   "処理": "check_resume_state で検査し、問題があれば ValueError にして何も書かない。問題が無ければ JSON（UTF-8・インデント 2・キー順固定）として atomic_write_json で path を置き換える。",
#   "引数": {
#     "path": "状態ファイルの保存先パス（str または PathLike）。同じフォルダに一時ファイルを作る。",
#     "state": "再開状態の dict。version は 1、step は 0 以上の int、arch と checkpoint は空でない str を持つこと。"
#   },
#   "戻り値": {
#     "型": "なし"
#   },
#   "副作用": "path の状態ファイルを原子的に置き換える。検査に失敗した時、または書き込みに失敗した時は path を変えない。一時ファイルも残さない。",
#   "エラー": "state が dict でない、または検査で問題が見つかった時は ValueError（問題の文を連ねたメッセージ）。書き込み時の OS 由来の例外はそのまま送出する。",
#   "補足": "既定では呼ばれない（trainer.py の再開経路には配線しない・オプトイン）。"
# }
def write_resume_state(path, state):
    # 書く前に検査する。不正な状態は一時ファイルすら作らず拒否する。
    result = check_resume_state(state)
    if not result["ok"]:
        raise ValueError("再開状態が不正です: " + "; ".join(result["errors"]))

    # 同じ検査済みの内容を、JSON の形で原子的に置き換える。
    atomic_write_json(path, state, ensure_ascii=False, indent=2, sort_keys=True)
