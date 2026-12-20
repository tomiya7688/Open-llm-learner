"""保持方針の結果を、人が読める日本語の一段落にするモジュール。

plan_checkpoint_keep の戻り値（keep・delete）を受け取り、残す件数と消す件数、
消す対象の名前を含む文を作る。ファイルの削除や入出力は行わず、標準ライブラリのみに依存する。
"""


# explain_keep_plan
# {
#   "責務": "保持方針（残す一覧と消す一覧）を、件数と削除対象の名前を含む日本語の一段落にする。",
#   "処理": [
#     "plan が dict かを確認し、違えば TypeError とする",
#     "keep と delete が無いこと、どちらも list であることを確認し、違えば ValueError とする",
#     "残す件数と消す件数を数えて、一文目の件数の文を作る",
#     "消す対象があれば、その名前を「、」で連ねた二文目を続ける",
#     "消す対象が無ければ、削除対象は無いという文を続ける"
#   ],
#   "引数": {
#     "plan": "plan_checkpoint_keep の戻り値。keep と delete の二つの list を持つ dict。"
#   },
#   "戻り値": {
#     "text": "残す件数と消す件数を含む日本語の一段落（文字列）。"
#   },
#   "副作用": "なし。plan を変更しない。",
#   "エラー": {
#     "TypeError": "plan が dict でない。",
#     "ValueError": "keep または delete が無い、または list でない。"
#   },
#   "補足": "消す対象の名前は delete の順（新しい順）をそのまま使う。名前が文字列でない要素は str() で文字列にしてから連ねる。"
# }
def explain_keep_plan(plan: dict) -> str:
    # 入力の型を先に確かめ、不正な値では文を作らないようにする。
    if not isinstance(plan, dict):
        raise TypeError("plan は dict で指定してください")
    # 残す一覧と消す一覧の両方が list であることを確認する。
    for key in ("keep", "delete"):
        if key not in plan:
            raise ValueError(f"plan に {key} がありません")
        if not isinstance(plan[key], list):
            raise ValueError(f"plan の {key} は list で指定してください")

    # 残す件数と消す件数を数える。
    keep_count = len(plan["keep"])
    delete_names = [str(name) for name in plan["delete"]]
    delete_count = len(delete_names)

    # 一文目は件数の文にする。
    text = f"残すチェックポイントは {keep_count} 件、削除する対象は {delete_count} 件です。"
    # 消す対象があれば、その名前を並べた文を続ける。
    if delete_count > 0:
        text += "削除する対象は " + "、".join(delete_names) + " です。"
    else:
        # 消す対象が無い場合は、その旨を明示する。
        text += "削除する対象はありません。"
    return text
