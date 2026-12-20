"""Markdown からコードブロックを取り出す code_fence_extract を配信 op として呼べるようにするモジュールです。"""

import code_fence_extract

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_code_fence_extract_op"


# {"責務": "配信 op の入力 params を検査し、code_fence_extract の結果を {\"blocks\": [...]} で返す", "処理": "params が dict か確かめ、markdown キーの有無を見る。markdown を code_fence_extract に渡し、結果を包む。params は変更しない", "引数": "params: dict。markdown（str）は必須", "戻り値": "dict。{\"blocks\": code_fence_extract の戻り値の blocks}", "フィールド": "なし", "副作用": "なし", "エラー": "params が dict でなければ TypeError。markdown が無ければ ValueError。markdown が文字列でなければ code_fence_extract の TypeError をそのまま伝える", "補足": "例外は握りつぶさず呼び出し元へ伝える。params は変更しない"}
def run(params: dict) -> dict:
    # 入力が dict であることを確かめる
    if not isinstance(params, dict):
        raise TypeError(f"params は dict である必要があります: {type(params).__name__}")

    # markdown の有無を確かめる。不足は値の誤りとして ValueError にする
    if "markdown" not in params:
        raise ValueError("必須の引数がありません: markdown")

    # 抽出は code_fence_extract に任せ、その例外はそのまま伝える
    result = code_fence_extract.code_fence_extract(params["markdown"])
    return {"blocks": result}
