# BPE の統合回数チェック（neo_bpe_merge_count_check）を、操作の入出力の形（dict で merge_count と vocab_limit を受け、判定結果の dict を返す）に包む薄い層。
# {"責務":{"module":"neo_bpe_merge_count_check の判定を、params の dict から merge_count と vocab_limit を取り出して呼ぶ操作として提供する"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","merge_count と vocab_limit が無い、または int（bool を除く）でなければ ValueError にする","neo_bpe_merge_count_check(merge_count, vocab_limit) の結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"merge_count または vocab_limit が無い、または int でない時"}}
from neo_bpe_merge_count_check import neo_bpe_merge_count_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_bpe_merge_count_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"params から merge_count と vocab_limit を取り出し、neo_bpe_merge_count_check の判定結果を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","merge_count と vocab_limit を必須の int（bool を除く）として取り出し、違えば ValueError","neo_bpe_merge_count_check(merge_count, vocab_limit) の結果をそのまま返す"],"引数":{"params":"merge_count と vocab_limit を持つ dict。省略可。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_bpe_merge_count_check の戻り値 {\"ok\": bool, \"problems\": [str]}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"merge_count または vocab_limit が無い、または int（bool を除く）でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # merge_count と vocab_limit は必須で、bool を除く int でなければならない
    merge_count = _required_int(params, "merge_count")
    vocab_limit = _required_int(params, "vocab_limit")

    # 判定は neo_bpe_merge_count_check に任せ、その結果をそのまま返す
    return neo_bpe_merge_count_check(merge_count, vocab_limit)


# {"責務":"params から必須の int を一つ取り出す","処理":["キーが無ければ ValueError","値が bool または int 以外なら ValueError","問題が無ければ値を返す"],"引数":{"params":"取り出し元の dict。変更しない","key":"取り出すキーの名前"},"戻り値":{"型":"int","内容":"params[key] の値"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"キーが無い、または int（bool を除く）でない時"}}
def _required_int(params: dict, key: str) -> int:
    # キーが無い時は必須の項目が欠けているため ValueError にする
    if key not in params:
        raise ValueError("%s は必須です" % key)
    value = params[key]
    # bool は int の一種だが、回数や上限としては受け付けない
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("%s は int で指定してください" % key)
    return value
