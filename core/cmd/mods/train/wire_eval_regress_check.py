# 点数の退行検査（utility_eval_regress_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_eval_regress_check の結果を、操作の入出力の形（dict の params を受けて dict で返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","params に now と prev が無ければ ValueError にする","now と prev が float でなければ ValueError にする","neo_eval_regress_check(now, prev) を呼び、結果が dict でなければ {\"result\": 結果} で包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"now か prev が無い時、または float でない時"}}
from neo_eval_regress_check import neo_eval_regress_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_eval_regress_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"今回の点数と前回の点数を受け取り、退行の検査結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","now と prev の有無と float かを確かめる","neo_eval_regress_check(now, prev) の結果を返す（dict でなければ result で包む）"],"引数":{"params":"now（float 0〜1、今回の点数）と prev（float 0〜1、前回の点数）を持つ dict。省略可。中身は変更しない"},"戻り値":{"型":"dict","内容":"neo_eval_regress_check の結果（{\"ok\": bool, \"problems\": [str]}）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"now か prev が無い時、または float でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（呼び出し側の dict は変更しない）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # 必須の now と prev が揃っているかを確かめる
    for name in ("now", "prev"):
        if name not in params:
            raise ValueError("%s は必須です" % name)
        # 退行検査は float の点数を前提にするため、それ以外は ValueError にする
        if not isinstance(params[name], float):
            raise ValueError("%s は float で指定してください: %s" % (name, type(params[name]).__name__))

    # 読むだけにし、呼び出し側の params は変えない
    result = neo_eval_regress_check(params["now"], params["prev"])

    # 結果が dict でない時は、呼び出し側の規格に合わせて result で包む
    if not isinstance(result, dict):
        return {"result": result}
    return result
