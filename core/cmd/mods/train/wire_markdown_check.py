"""Markdown の表示崩れ検査 check_markdown を配信 op として呼べるようにするモジュールです。"""

from markdown_check import check_markdown

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_markdown_check_op"

# 必須の引数名の一覧です。
_REQUIRED_KEYS = ("text",)


# {"責務": "配信 op の入力 params を検査し、check_markdown の結果を dict のまま返す", "処理": "params が dict か確かめ、必須キー text の有無を見る。text を check_markdown に渡し、その戻り値をそのまま返す", "引数": "params: dict。text（str）は必須。", "戻り値": "dict。{\"ok\": bool, \"errors\": list[str]}（check_markdown の戻り値と同じ形）", "エラー": "params が dict でなければ TypeError。必須キーが無ければ ValueError。text が str でなければ check_markdown の ValueError をそのまま伝える", "補足": "例外は握りつぶさず呼び出し元へ伝える。params は変更しない。check_markdown は純粋関数なので副作用は無い"}
def run(params: dict) -> dict:
    # 入力が dict であることを確かめる
    if not isinstance(params, dict):
        raise TypeError(f"params は dict である必要があります: {type(params).__name__}")

    # 必須キーの有無を確かめる。不足は値の誤りとして ValueError にする
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError(f"必須の引数がありません: {', '.join(missing)}")

    # 型の検査は check_markdown に任せ、その例外はそのまま伝える
    return check_markdown(params["text"])
