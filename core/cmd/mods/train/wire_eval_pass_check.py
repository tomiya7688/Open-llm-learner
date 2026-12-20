# 評価スコアの合否判定（utility_eval_pass_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_eval_pass_check.eval_pass_check の判定を、操作の入出力の形（dict で score と threshold を受け、判定結果の dict を返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","score と threshold の両方が必須で、数値（bool を除く）であることを確かめる","eval_pass_check(score, threshold) を呼び、その結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"score または threshold が無い、または数値でない時"}}
from neo_eval_pass_check import eval_pass_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_eval_pass_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"必須の数値引数 1 つを params から取り出し、数値でなければ ValueError にする","処理":["キーが無ければ ValueError","bool は数値として扱わず ValueError","int か float でなければ ValueError"],"引数":{"params":"読み取り専用の dict","key":"取り出すキーの名前"},"戻り値":{"型":"int または float","内容":"params[key] の値"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"キーが無い、または数値でない時"}}
def _require_number(params: dict, key: str):
    # キーが無い時は必須不足として扱う
    if key not in params:
        raise ValueError("%s は必須です" % key)
    value = params[key]
    # bool は int の一種だが、数値の指定としては受け付けない
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("%s は数値で指定してください: %s" % (key, type(value).__name__))
    return value


# {"責務":"score と threshold から合否判定を行い、判定結果の dict を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","score と threshold を必須の数値として取り出す","eval_pass_check の結果をそのまま返す"],"引数":{"params":"score と threshold を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"{\"ok\": 真偽値, \"problems\": 理由の文字列のリスト}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"score または threshold が無い、数値でない、または有限でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # 必須の数値を取り出す（どちらか欠けると ValueError）
    score = _require_number(params, "score")
    threshold = _require_number(params, "threshold")

    # 判定結果は eval_pass_check が新しい dict として返すため、呼び出し側の値を共有しない
    return eval_pass_check(score, threshold)
