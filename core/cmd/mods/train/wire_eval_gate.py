# Neo の評価の判定（neo_eval_gate.judge）を、操作の規格（dict で受けて dict で返す）に合わせて包む薄い層。
# {"責務":{"module":"neo_eval_gate.judge を、params の dict から diff と pooled_stdev を取り出して呼ぶ操作の形に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","diff と pooled_stdev が無い、または数値でなければ ValueError にする","judge(diff, pooled_stdev) の結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"diff または pooled_stdev が無い時、または数値でない時（bool を含む）"}}
from neo_eval_gate import judge

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_eval_gate_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"params から数値の引数を 1 つ取り出し、無い・数値でない時は ValueError にする","処理":["params に name の鍵があるか確かめる","値が bool でなく int か float なら返す"],"引数":{"params":"読むだけの dict","name":"取り出す鍵の名前"},"戻り値":{"型":"int または float","内容":"取り出した数値"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"鍵が無い時、または値が数値でない時（bool を含む）"}}
def _get_number(params: dict, name: str):
    # 鍵が無い時は必須の引数が無いとして ValueError にする
    if name not in params:
        raise ValueError(name + " は必須の引数です")

    value = params[name]
    # bool は int の一種だが、数値の差としては不正なので除く
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + " は数値（int か float）で指定してください")
    return value


# {"責務":"判定の入力を params から取り出し、judge の結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","diff と pooled_stdev を数値として取り出す","judge(diff, pooled_stdev) の結果をそのまま返す"],"引数":{"params":"diff と pooled_stdev を持つ dict か省略。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"judge の結果。verdict（差あり か 保留）と reason を持つ"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"diff または pooled_stdev が無い時、または数値でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（呼び出し側の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # 必須の 2 つの数値を取り出す（無ければ ValueError）
    diff = _get_number(params, "diff")
    pooled_stdev = _get_number(params, "pooled_stdev")

    # 判定の結果は judge が新しい dict として作るため、そのまま返す
    return judge(diff, pooled_stdev)
