"""データセット正規化の処理を、オペレーション用の params（dict）から呼べるようにする接続層。"""

from dataset_normalize import normalize_lines

OP_NAME = "utility_dataset_normalize_op"

# 省略可能なキー。params にある場合だけ normalize_lines へ渡す。
_OPTIONAL_KEYS = ("dedupe", "collapse", "max_chars")


# {"責務": "params から normalize_lines を呼び、整えた行を dict で返す",
#  "処理": ["params が dict かを確かめる", "必須キー lines の有無を確かめる", "省略可能なキーだけ引数に詰める", "normalize_lines を呼び、行のリストを取り出す", "{\"lines\": 行のリスト} を返す"],
#  "引数": "params: 必須キー lines（文字列の列）、省略可能キー dedupe・collapse・max_chars。dict を変更しない",
#  "戻り値": "{\"lines\": 正規化後の行のリスト}",
#  "フィールド": "なし",
#  "副作用": "なし",
#  "エラー": "params が dict でなければ TypeError、lines が無ければ ValueError",
#  "補足": "normalize_lines は (行のリスト, 内訳) を返すため、先頭の行のリストだけを使う"}
def run(params: dict) -> dict:
    if not isinstance(params, dict):
        raise TypeError("params は dict である必要があります")
    if "lines" not in params:
        raise ValueError("必須キー lines がありません")

    # 元の params を変えないよう、引数は新しい dict に詰めて渡す。
    kwargs = {key: params[key] for key in _OPTIONAL_KEYS if key in params}
    out, _stats = normalize_lines(params["lines"], **kwargs)
    return {"lines": out}
