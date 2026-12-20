# 選択チェックの結果を取り出す操作（utility_bench_pick_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_bench_pick_check.neo_bench_pick_check の結果を、操作の入出力の形（params の count を受けて dict で返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","count が無い・int でない（bool を除く）時は ValueError にする","neo_bench_pick_check(count) の結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"count が無い、または int でない時"}}
from neo_bench_pick_check import neo_bench_pick_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_bench_pick_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"count を受けて選択チェックの結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","count が無い・int でない・bool の時は ValueError","neo_bench_pick_check(count) の結果を返す"],"引数":{"params":"count（int）を持つ dict。省略可。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_bench_pick_check(count) の結果"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"count が無い、または int でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # count は必須の int とする（bool は int の部分型だが、件数として意味がないので除く）
    if "count" not in params:
        raise ValueError("params に count が必要です")
    count = params["count"]
    if isinstance(count, bool) or not isinstance(count, int):
        raise ValueError("count は int にしてください: %s" % type(count).__name__)

    # 結果はそのまま返す（params は変更しない）
    return neo_bench_pick_check(count)
