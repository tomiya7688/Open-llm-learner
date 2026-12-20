# 再試行回数の検査（neo_agent_retry_count_check）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_agent_retry_count_check の結果を、操作の入出力の形（dict で受けて count を読み、検査結果の dict で返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","params[\"count\"] が無い、または int（bool を除く）でなければ ValueError にする","neo_agent_retry_count_check(count) を呼び、その結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"count が無い、または int でない時（bool を含む）"}}
from neo_agent_retry_count_check import neo_agent_retry_count_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_agent_retry_count_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"再試行回数を検査し、その結果を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","count が無い、または int（bool を除く）でなければ ValueError","neo_agent_retry_count_check(count) の結果をそのまま返す"],"引数":{"params":"count を持つ dict か省略。params は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_agent_retry_count_check の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"count が無い、または int でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # count は必須で、回数として int（bool を除く）であることを要求する
    if "count" not in params:
        raise ValueError("params に count を指定してください")
    count = params["count"]
    if isinstance(count, bool) or not isinstance(count, int):
        raise ValueError("count は int にしてください: %s" % type(count).__name__)

    # 検査結果は neo 側が新しい dict として返すため、そのまま返す
    return neo_agent_retry_count_check(count)
