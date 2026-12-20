"""学習データと評価データの重複検査 find_eval_overlap を配信 op として呼べるようにするモジュールです。"""

from eval_overlap import find_eval_overlap

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_eval_overlap_op"

# 必須の引数名の一覧です。
_REQUIRED_KEYS = ("train_lines", "eval_lines")


# {"責務": "配信 op の入力 params を検査し、find_eval_overlap の結果を {\"overlap_indices\": [...]} で返す", "処理": "params が dict か確かめ、必須キーの有無を見る。train_lines と eval_lines を find_eval_overlap に渡し、返された行番号の list を包む", "引数": "params: dict。train_lines（list[str]）・eval_lines（list[str]）は必須", "戻り値": "dict。{\"overlap_indices\": [...]}（評価データのうち学習データと一致する行番号の list[int]、0 始まり、入力順。一致が無ければ空の list）", "フィールド": "なし", "副作用": "なし。params と渡された list は変更しない", "エラー": "params が dict でなければ TypeError。必須キーが無ければ ValueError。値の型の誤り（list でない・要素が str でない）は find_eval_overlap の TypeError をそのまま伝える", "補足": "例外は握りつぶさず呼び出し元へ伝える。検査の中身は find_eval_overlap に任せ、ここでは重複させない"}
def run(params: dict) -> dict:
    # 入力が dict であることを確かめる
    if not isinstance(params, dict):
        raise TypeError(f"params は dict である必要があります: {type(params).__name__}")

    # 必須キーの有無を確かめる。不足は値の誤りとして ValueError にする
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError(f"必須の引数がありません: {', '.join(missing)}")

    # 型と中身の検査は find_eval_overlap に任せ、その例外はそのまま伝える
    overlap_indices = find_eval_overlap(params["train_lines"], params["eval_lines"])
    return {"overlap_indices": overlap_indices}
