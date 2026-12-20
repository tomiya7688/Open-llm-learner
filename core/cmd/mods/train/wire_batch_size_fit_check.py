# バッチサイズが空きメモリに収まるかの判定（neo_batch_size_fit_check）を、操作の入出力の形（dict で batch_width と free_gb を受け、判定結果の dict を返す）に包む薄い層。
# {"責務":{"module":"neo_batch_size_fit_check の判定を、params の dict から batch_width と free_gb を取り出して呼ぶ操作として提供する"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","batch_width が無い、または int（bool を除く）でなければ ValueError にする","free_gb が無い、または int か float（bool を除く）でなければ ValueError にする","batch_size_fit_check(batch_width, free_gb) の結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"batch_width または free_gb が無い、または型が違う時"}}
from neo_batch_size_fit_check import batch_size_fit_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_batch_size_fit_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"params から batch_width と free_gb を取り出し、batch_size_fit_check の判定結果を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","batch_width を int、free_gb を int か float として取り出し、違えば ValueError","batch_size_fit_check(batch_width, free_gb) の結果をそのまま返す"],"引数":{"params":"batch_width と free_gb を持つ dict。省略可。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"batch_size_fit_check の戻り値をそのまま返す"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"batch_width または free_gb が無い、または型が違う時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # batch_width は int、free_gb は int か float が必須（bool は除く）
    batch_width = _required_number(params, "batch_width", (int,))
    free_gb = _required_number(params, "free_gb", (int, float))

    # 判定は batch_size_fit_check に任せ、その結果をそのまま返す
    return batch_size_fit_check(batch_width, free_gb)


# {"責務":"params から必須の数値を一つ取り出す","処理":["キーが無ければ ValueError","値が bool か、許可された型でなければ ValueError","問題が無ければ値を返す"],"引数":{"params":"取り出し元の dict。変更しない","key":"取り出すキーの名前","types":"許可する型の tuple"},"戻り値":{"型":"int または float","内容":"params[key] の値"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"キーが無い、または許可された型でない時（bool は常に除く）"}}
def _required_number(params: dict, key: str, types: tuple):
    # キーが無い時は必須の項目が欠けているため ValueError にする
    if key not in params:
        raise ValueError("%s は必須です" % key)
    value = params[key]
    # bool は int の一種だが、バッチ幅や空きメモリとしては受け付けない
    if isinstance(value, bool) or not isinstance(value, types):
        raise ValueError("%s の型が正しくありません" % key)
    return value
