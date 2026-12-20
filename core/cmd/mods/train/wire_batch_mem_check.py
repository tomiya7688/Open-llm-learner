# バッチ分のメモリ容量チェック（neo_batch_mem_check）を、操作の入出力の形（dict で batches・per_batch_mb・free_mb を受け、判定結果の dict を返す）に包む薄い層。
# {"責務":{"module":"neo_batch_mem_check の判定を、params の dict から batches・per_batch_mb・free_mb を取り出して呼ぶ操作として提供する"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","batches が無い、または int（bool を除く）でなければ ValueError にする","per_batch_mb と free_mb が無い、または int か float（bool を除く）でなければ ValueError にする","neo_batch_mem_check(batches, per_batch_mb, free_mb) の結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"batches・per_batch_mb・free_mb のいずれかが無い、または型が違う時"}}
from neo_batch_mem_check import neo_batch_mem_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_batch_mem_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"params から batches・per_batch_mb・free_mb を取り出し、neo_batch_mem_check の判定結果を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","batches を int（bool を除く）、per_batch_mb と free_mb を int か float（bool を除く）として取り出し、違えば ValueError","neo_batch_mem_check(batches, per_batch_mb, free_mb) の結果をそのまま返す"],"引数":{"params":"batches・per_batch_mb・free_mb を持つ dict。省略可。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_batch_mem_check の戻り値 {\"ok\": bool, \"problems\": [str]}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必要な項目が無い、または型が違う時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # batches は int、容量と空きは int か float を必須とし、bool は受け付けない
    batches = _required_number(params, "batches", (int,))
    per_batch_mb = _required_number(params, "per_batch_mb", (int, float))
    free_mb = _required_number(params, "free_mb", (int, float))

    # 判定は neo_batch_mem_check に任せ、その結果をそのまま返す
    return neo_batch_mem_check(batches, per_batch_mb, free_mb)


# {"責務":"params から必須の数値を一つ取り出す","処理":["キーが無ければ ValueError","値が bool、または許可された型以外なら ValueError","問題が無ければ値を返す"],"引数":{"params":"取り出し元の dict。変更しない","key":"取り出すキーの名前","types":"許可する型の tuple（bool は別に除外する）"},"戻り値":{"型":"int または float","内容":"params[key] の値"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"キーが無い、または bool・許可されない型の時"}}
def _required_number(params: dict, key: str, types: tuple):
    # キーが無い時は必須の項目が欠けているため ValueError にする
    if key not in params:
        raise ValueError("%s は必須です" % key)
    value = params[key]
    # bool は int の一種だが、バッチ数や容量としては受け付けない
    if isinstance(value, bool) or not isinstance(value, types):
        raise ValueError("%s は数値で指定してください" % key)
    return value
