"""学習データの重複検出（data_contamination.find_duplicates）を運用の入口へつなぐ薄いラッパー。"""

import data_contamination

# 運用の op 名。登録や呼び出しで使う識別子
OP_NAME = "utility_data_contamination_op"


# {"責務": "学習データの重複検出を params から呼び出し、結果を辞書で返す", "処理": "params の texts を find_duplicates に渡し、結果を duplicates キーに入れて返す", "引数": "params: texts を含む辞書（texts は文字列の反復可能な列）", "戻り値": "{\"duplicates\": 重複した位置の組の列（list[list[int]]）}", "フィールド": "なし", "副作用": "なし", "エラー": "params が dict でなければ TypeError、texts キーが無ければ ValueError", "補足": "params は変更しない。重複判定の中身は data_contamination 側に任せる。"}
def run(params: dict) -> dict:
    # 辞書以外は受け付けず、型の誤りを早い段階で知らせる
    if not isinstance(params, dict):
        raise TypeError("params は dict でなければなりません")
    # texts が無い呼び出しは入力の欠落として扱う
    if "texts" not in params:
        raise ValueError("params に texts がありません")
    # 元の params を書き換えないように、値を読むだけにする
    duplicates = data_contamination.find_duplicates(params["texts"])
    return {"duplicates": duplicates}
