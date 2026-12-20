# 評価の間隔（every）の確認操作（utility_train_eval_every_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_train_eval_every_check の結果を、操作の入出力の形（dict で受けて結果の dict を返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","params に every が無い・int でない時は ValueError にする","neo_train_eval_every_check(every) の結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"every が無い時、または int でない時（bool を含む）"}}
from neo_train_eval_every_check import neo_train_eval_every_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_train_eval_every_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"評価の間隔（every）を取り出し、確認結果の dict を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","every が無い・int（bool を除く）でない時は ValueError","neo_train_eval_every_check(every) の結果を返す"],"引数":{"params":"every（int）を持つ dict。省略可。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_train_eval_every_check の結果（ok と problems）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"every が無い時、または int でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # every が無い、または int（bool を除く）でない時は値の誤りとして ValueError にする
    if "every" not in params:
        raise ValueError("params に every を指定してください")
    every = params["every"]
    if isinstance(every, bool) or not isinstance(every, int):
        raise ValueError("every は int で指定してください: %s" % type(every).__name__)

    # 確認結果の dict は新しく作られるため、呼び出し側の値を共有しない
    return neo_train_eval_every_check(every)
