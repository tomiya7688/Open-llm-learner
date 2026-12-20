"""検索語の重複除去の純粋関数 dedupe_search_terms を配信 op として呼べるようにするモジュールです。"""

from search_terms_dedupe import dedupe_search_terms

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_search_terms_op"

# 必須の引数名の一覧です。
_REQUIRED_KEYS = ("terms",)


# {"責務": "配信 op の入力 params を検査し、dedupe_search_terms の結果を {\"terms\": [...]} で返す", "処理": "params が dict か確かめ、必須キー terms の有無を見る。terms を dedupe_search_terms に渡して結果を包む", "引数": "params: dict。terms（list[str]）は必須", "戻り値": "dict。{\"terms\": [...]}（正規化し重複と空の語を除いた list[str]）", "エラー": "params が dict でなければ TypeError。terms が無ければ ValueError。terms の型の誤りは dedupe_search_terms の TypeError をそのまま伝える", "補足": "例外は握りつぶさず呼び出し元へ伝える。params は変更しない"}
def run(params: dict) -> dict:
    # 入力が dict であることを確かめる
    if not isinstance(params, dict):
        raise TypeError(f"params は dict である必要があります: {type(params).__name__}")

    # 必須キーの有無を確かめる。不足は値の誤りとして ValueError にする
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError(f"必須の引数がありません: {', '.join(missing)}")

    # 検査は dedupe_search_terms に任せ、その例外はそのまま伝える
    terms = dedupe_search_terms(params["terms"])
    return {"terms": terms}
