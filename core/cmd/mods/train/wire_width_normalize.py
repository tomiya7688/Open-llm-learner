"""全角と半角の統一の純粋関数 normalize_width_ja を配信 op として呼べるようにするモジュールです。"""

from width_normalize_ja import normalize_width_ja

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_width_normalize_op"

# 必須の引数名の一覧です。
_REQUIRED_KEYS = ("text",)


# {"責務": "配信 op の入力 params を検査し、normalize_width_ja の結果を {\"text\": 結果} で返す", "処理": "params が dict か確かめ、必須キー text の有無を見る。text を normalize_width_ja に渡し、その戻り値を包む", "引数": "params: dict。text（str）は必須", "戻り値": "dict。{\"text\": 変換後の str}", "エラー": "params が dict でなければ TypeError。text が無ければ ValueError。text の型の誤りは normalize_width_ja の TypeError をそのまま伝える", "補足": "例外は握りつぶさず呼び出し元へ伝える。params は変更しない。副作用はない"}
def run(params: dict) -> dict:
    # 入力が dict であることを確かめる
    if not isinstance(params, dict):
        raise TypeError(f"params は dict である必要があります: {type(params).__name__}")

    # 必須キー text の有無を確かめる。不足は値の誤りとして ValueError にする
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError(f"必須の引数がありません: {', '.join(missing)}")

    # 検査は normalize_width_ja に任せ、その例外はそのまま伝える
    text = normalize_width_ja(params["text"])
    return {"text": text}
