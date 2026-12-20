"""学習用テキストの重複除去 dedupe_lines を配信 op として呼べるようにするモジュールです。"""

from corpus_dedupe import dedupe_lines

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_corpus_dedupe_op"

# 必須の引数名の一覧です。
_REQUIRED_KEYS = ("lines",)


# {"責務": "配信 op の入力 params を検査し、dedupe_lines の結果を {\"result\": [...]} で返す", "処理": "params が dict か確かめ、必須キー lines の有無を見る。lines を dedupe_lines に渡し、戻り値の list を包んで返す", "引数": "params: dict。lines（list または tuple の str 行）は必須", "戻り値": "dict。{\"result\": [...]}（重複と空白だけの行を除いた str の list）", "エラー": "params が dict でなければ TypeError。必須キーが無ければ ValueError。lines の型・要素の誤りは dedupe_lines の ValueError をそのまま伝える", "補足": "例外は握りつぶさず呼び出し元へ伝える。params と lines は変更しない"}
def run(params: dict) -> dict:
    # 入力が dict であることを確かめる
    if not isinstance(params, dict):
        raise TypeError(f"params は dict である必要があります: {type(params).__name__}")

    # 必須キーの有無を確かめる。不足は値の誤りとして ValueError にする
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError(f"必須の引数がありません: {', '.join(missing)}")

    # 検査は dedupe_lines に任せ、その例外はそのまま伝える
    result = dedupe_lines(params["lines"])
    return {"result": result}
