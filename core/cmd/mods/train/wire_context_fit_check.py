# 文脈長の適合検査（utility_context_fit_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_context_fit_check.context_fit_check の結果を、操作の入出力の形（params の dict から context_len と max_len を取り出して検査結果の dict を返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","context_len と max_len が無い、または int（bool を除く）でなければ ValueError にする","context_fit_check(context_len, max_len) を呼び、その結果を返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"context_len または max_len が無い、または int でない時"}}
from neo_context_fit_check import context_fit_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_context_fit_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"必須の context_len と max_len を int として取り出し、文脈長の適合検査の結果を返す","処理":["必須キーが無ければ ValueError","値が int でない（bool を含む）なら ValueError","検査は context_fit_check に任せ、その結果をそのまま返す"],"引数":{"context_len":"文脈長の int（bool 不可）","max_len":"学習時の最大長の int（bool 不可）"},"戻り値":{"型":"なし","内容":"取り出した値で作った引数を context_fit_check に渡す"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い、または int でない時"}}
def _required_int(params: dict, key: str) -> int:
    # キーが無い時は ValueError にする
    if key not in params:
        raise ValueError("%s が必要です" % key)
    value = params[key]
    # bool は整数として扱わず、int 以外も ValueError にする
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("%s は int で指定してください" % key)
    return value


# {"責務":"文脈長の適合検査を行い、結果の dict を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","context_len と max_len を必須 int として取り出す","context_fit_check の結果をそのまま返す"],"引数":{"params":"context_len と max_len を持つ dict。省略可。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"{\"ok\": bool, \"problems\": list[str]} の形の検査結果"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"context_len または max_len が無い、または int でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（呼び出し元の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # 必須の値を取り出す（無い・int でない時は ValueError）
    context_len = _required_int(params, "context_len")
    max_len = _required_int(params, "max_len")

    # 検査結果をそのまま返す
    return context_fit_check(context_len, max_len)
