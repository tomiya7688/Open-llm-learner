"""言語コードの形の検査 check_lang_code を配信 op として呼べるようにするモジュールです。"""

from lang_code_check import check_lang_code

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_lang_code_op"

# 必須の引数名の一覧です。
_REQUIRED_KEYS = ("code",)


# {"責務": "配信 op の入力 params を検査し、check_lang_code の結果を {\"valid\": bool} で返す", "処理": "params が dict か確かめ、必須キー code の有無を見る。code を check_lang_code に渡して結果を包む", "引数": "params: dict。code（str）は必須で、言語コードの文字列（例: ja, en-US）", "戻り値": "dict。{\"valid\": True} または {\"valid\": False}", "エラー": "params が dict でなければ TypeError。必須キーが無ければ ValueError。code が str でなければ check_lang_code の TypeError をそのまま伝える", "補足": "例外は握りつぶさず呼び出し元へ伝える。params は変更しない"}
def run(params: dict) -> dict:
    # 入力が dict であることを確かめる
    if not isinstance(params, dict):
        raise TypeError(f"params は dict である必要があります: {type(params).__name__}")

    # 必須キーの有無を確かめる。不足は値の誤りとして ValueError にする
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError(f"必須の引数がありません: {', '.join(missing)}")

    # 検査は check_lang_code に任せ、その例外はそのまま伝える
    valid = check_lang_code(params["code"])
    return {"valid": valid}
