"""会議の決定事項の抜き出し decision_extract.extract_decisions を配信 op として呼べるようにするモジュールです。"""

from decision_extract import extract_decisions

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_decision_extract_op"

# 必須の引数名です。
_REQUIRED_KEY = "lines"

# 任意の引数名です。ある時だけ extract_decisions に渡します。
_OPTIONAL_KEY = "markers"


# {"責務": "配信 op の入力 params を検査し、extract_decisions の結果を {\"decisions\": [...]} で返す", "処理": "params が dict か確かめ、必須の lines が無ければ ValueError にする。markers があれば渡し、無ければ渡さず extract_decisions の検査に任せる。結果を decisions に包む", "引数": "params: dict。lines（list[str]）は必須。markers（list[str]）は任意", "戻り値": "dict。{\"decisions\": 目印を含む行のリスト}", "エラー": "params が dict でなければ TypeError。lines が無ければ ValueError。markers が無い場合と値の誤りは extract_decisions の ValueError をそのまま伝える", "副作用": "なし。params は変更しない", "補足": "例外は握りつぶさず呼び出し元へ伝える。markers には既定値を置かない（元の関数に既定値が無いため）"}
def run(params: dict) -> dict:
    # 入力が dict であることを確かめる
    if not isinstance(params, dict):
        raise TypeError(f"params は dict である必要があります: {type(params).__name__}")

    # 必須の lines が無ければ値の誤りとして ValueError にする
    if _REQUIRED_KEY not in params:
        raise ValueError(f"必須の引数がありません: {_REQUIRED_KEY}")

    lines = params[_REQUIRED_KEY]

    # markers は指定された時だけ渡す。無い場合は None を渡し、extract_decisions の検査で ValueError にする
    markers = params[_OPTIONAL_KEY] if _OPTIONAL_KEY in params else None

    # 抜き出しと値の検査は extract_decisions に任せ、その例外はそのまま伝える
    decisions = extract_decisions(lines, markers)
    return {"decisions": decisions}
