"""行の文字数による絞り込みの純粋関数 filter_lines_by_length を配信 op として呼べるようにするモジュールです。"""

from line_length_filter import filter_lines_by_length

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_line_filter_op"

# 必須の引数名の一覧です。
_REQUIRED_KEYS = ("lines", "min_chars", "max_chars")


# {"責務": "配信 op の入力 params を検査し、filter_lines_by_length の結果を {\"lines\": 結果} で返す", "処理": "params が dict か確かめ、必須キーの有無を見る。lines・min_chars・max_chars を filter_lines_by_length に渡し、結果を包む", "引数": "params: dict。lines（str の list）・min_chars（int）・max_chars（int）はすべて必須", "戻り値": "dict。{\"lines\": 範囲内の行のリスト}（入力順を保つ。該当が無ければ空のリスト）", "フィールド": "なし。", "副作用": "なし。params と params の lines は変更しない。", "エラー": "params が dict でなければ TypeError。必須キーが無ければ ValueError。値の型・範囲の誤りは filter_lines_by_length の TypeError・ValueError をそのまま伝える", "補足": "例外は握りつぶさず呼び出し元へ伝える。検査は filter_lines_by_length に任せる"}
def run(params: dict) -> dict:
    # 入力が dict であることを確かめる
    if not isinstance(params, dict):
        raise TypeError(f"params は dict である必要があります: {type(params).__name__}")

    # 必須キーの有無を確かめる。不足は値の誤りとして ValueError にする
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError(f"必須の引数がありません: {', '.join(missing)}")

    # 検査は filter_lines_by_length に任せ、その例外はそのまま伝える
    lines = filter_lines_by_length(
        params["lines"],
        params["min_chars"],
        params["max_chars"],
    )
    return {"lines": lines}
