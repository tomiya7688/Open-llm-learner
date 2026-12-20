"""CSV プロファイルを utility 操作として呼び出す薄いラッパー。"""

import csv_profile

# 操作名（utility 操作の登録に使う識別子）
OP_NAME = "utility_csv_profile_op"


# {"責務": "CSV 文字列の列プロファイルを操作の入出力形式に包んで返す", "処理": "params から csv_text を取り出して csv_profile.profile_csv に渡し、結果を profile キーに入れて返す", "引数": "params: csv_text を含む dict（変更しない）", "戻り値": "{\"profile\": profile_csv の戻り値} の dict", "フィールド": "なし", "副作用": "なし", "エラー": "params が dict でない場合は TypeError、csv_text が無い場合は ValueError、CSV として不正な場合は profile_csv の ValueError", "補足": "入力 dict は書き換えない。profile_csv の詳細な検査は csv_profile.py 側に任せる"}
def run(params: dict) -> dict:
    # 入力の形を先に確かめ、後段の処理で分かりにくい例外にならないようにする
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください")
    if "csv_text" not in params:
        raise ValueError("csv_text が必要です")
    # 元の dict を変えないよう、値を取り出すだけにする
    profile = csv_profile.profile_csv(params["csv_text"])
    return {"profile": profile}
