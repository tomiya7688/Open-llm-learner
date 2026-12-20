"""文字化け修復の純粋関数 repair_bad_text を配信 op として呼べるようにするモジュールです。"""

from bad_text_repair import repair_bad_text

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_bad_text_repair_op"

# 必須の引数名の一覧です。
_REQUIRED_KEYS = ("lines", "mode")


# {"責務": "配信 op の入力 params を検査し、repair_bad_text の結果を {\"repaired\": [...]} で返す", "処理": "params が dict か確かめ、必須キーの有無を見る。lines と mode を repair_bad_text に渡し、結果を包む", "引数": "params: dict。lines（list[str]）・mode（remove または replace）は必須", "戻り値": "dict。{\"repaired\": 修復後の行のリスト}（行数は lines と同じ）", "エラー": "params が dict でなければ TypeError。必須キーが無ければ ValueError。値の型・mode の誤りは repair_bad_text の TypeError・ValueError をそのまま伝える", "補足": "例外は握りつぶさず呼び出し元へ伝える。params と lines は変更しない"}
def run(params: dict) -> dict:
    # 入力が dict であることを確かめる
    if not isinstance(params, dict):
        raise TypeError(f"params は dict である必要があります: {type(params).__name__}")

    # 必須キーの有無を確かめる。不足は値の誤りとして ValueError にする
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError(f"必須の引数がありません: {', '.join(missing)}")

    # 検査は repair_bad_text に任せ、その例外はそのまま伝える
    repaired = repair_bad_text(params["lines"], params["mode"])
    return {"repaired": repaired}
