"""char_split の処理を、パラメータ辞書で呼べるように包む薄い接続層。"""

from char_split import char_inventory, split_chars

# 演算子の名前。呼び出し側が処理を識別するために使う。
OP_NAME = "utility_char_split_op"


# {"責務": "文字単位の分割・一覧化を、パラメータ辞書から呼び出せる形にする", "処理": "params を検査し、mode に応じて split_chars か char_inventory を呼ぶ", "引数": "params（dict）。必須キー text（str）、任意キー mode（split または inventory、省略時 split）", "戻り値": "mode=split なら {chars: 1文字ずつの列}、mode=inventory なら {inventory: (文字, 回数) の列}", "フィールド": "なし", "副作用": "なし", "エラー": "params が dict でない時は TypeError、text 欠落・mode が不正な時は ValueError", "補足": "params は変更しない。text の型不正は char_split 側の TypeError をそのまま伝える"}
def run(params: dict) -> dict:
    # 辞書以外は受け付けない
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください")
    # 必須の text が無ければ処理できない
    if "text" not in params:
        raise ValueError("text は必須です")
    text = params["text"]
    # 省略時は split とする
    mode = params.get("mode", "split")
    if mode == "split":
        return {"chars": split_chars(text)}
    if mode == "inventory":
        return {"inventory": char_inventory(text)}
    raise ValueError("mode は split か inventory にしてください")
