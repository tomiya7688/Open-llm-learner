"""対訳データの検査の純粋関数 check_pairs を配信 op として呼べるようにするモジュールです。"""

from parallel_pair_check import check_pairs

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_parallel_pair_op"

# 必須の引数名の一覧です。
_REQUIRED_KEYS = ("pairs",)


# {"責務": "配信 op の入力 params を検査し、check_pairs の問題一覧を {\"problems\": [...]} で返す", "処理": "params が dict か確かめ、必須キー pairs の有無を見る。max_ratio が省略されていれば 4.0 とし、check_pairs に渡して結果を包む", "引数": "params: dict。pairs（（原文 str, 訳文 str）の列）は必須、max_ratio（数）は省略可", "戻り値": "dict。{\"problems\": [...]}（problems は問題の文字列の list。問題がなければ空の list）", "エラー": "params が dict でなければ TypeError。必須キーが無ければ ValueError。値の型・形の誤りは check_pairs の ValueError をそのまま伝える", "補足": "例外は握りつぶさず呼び出し元へ伝える。params は変更しない。検査は純粋で外部への通信や保存を行わない"}
def run(params: dict) -> dict:
    # 入力が dict であることを確かめる
    if not isinstance(params, dict):
        raise TypeError(f"params は dict である必要があります: {type(params).__name__}")

    # 必須キーの有無を確かめる。不足は値の誤りとして ValueError にする
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError(f"必須の引数がありません: {', '.join(missing)}")

    # max_ratio は省略可。省略時は check_pairs の既定値 4.0 として扱う
    max_ratio = params.get("max_ratio", 4.0)

    # 検査は check_pairs に任せ、その例外はそのまま伝える
    problems = check_pairs(params["pairs"], max_ratio)
    return {"problems": problems}
