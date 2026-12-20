# データセット分割の処理を、utility の操作（run）として呼び出せるようにする薄い接続層。
# {"責務":{"module":"dataset_split の割合検査と分割を、params の辞書から呼べる形にする"},
#  "処理":["params を検査する","割合を check_ratios で検査する","units があれば make_split で分ける"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし（params を書き換えない）"}}
from dataset_split import check_ratios, make_split

OP_NAME = "utility_dataset_split_op"


# {"責務":"データセット分割の操作を実行し、分割結果を辞書で返す","処理":"params の形を検査し、割合を検査し、units があれば分割する",
#  "引数":"params: dict。必須キー ratios（3 要素の割合）、任意キー units（行の列）、seed・method（make_split と同じ）",
#  "戻り値":"{\"ok\": True} または units がある時は {\"ok\": True, \"split\": {train, validation, test}}",
#  "フィールド":"なし","副作用":"なし","エラー":"params が dict でない時は TypeError。ratios が無い・割合が不正な時は ValueError",
#  "補足":"params は書き換えない。分割の seed と method は省略時に make_split の既定を使う"}
def run(params: dict) -> dict:
    # 辞書以外は操作の入力として受け付けない
    if not isinstance(params, dict):
        raise TypeError("params は dict で渡してください")
    if "ratios" not in params:
        raise ValueError("ratios が必要です")
    ratios = params["ratios"]
    # 割合が不正なら分割の前に止める
    check_ratios(ratios)
    if "units" not in params:
        return {"ok": True}
    # 分割の引数は params から読むだけで、元の辞書は変えない
    kwargs = {}
    if "seed" in params:
        kwargs["seed"] = params["seed"]
    if "method" in params:
        kwargs["method"] = params["method"]
    split = make_split(params["units"], ratios, **kwargs)
    return {"ok": True, "split": split}
