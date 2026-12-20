# チェックポイント保存間隔の検査（utility_checkpoint_interval_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_checkpoint_interval_check の結果を、操作の入出力の形（params の dict で受けて検査結果の dict を返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","interval と total_steps の両方が int（bool を除く）で存在することを確認する","neo_checkpoint_interval_check(interval, total_steps) の結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"interval か total_steps が無い時、または int でない時"}}
from neo_checkpoint_interval_check import neo_checkpoint_interval_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_checkpoint_interval_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 必須の整数パラメータの名前（順に確認する）
_REQUIRED_INT_KEYS = ("interval", "total_steps")


# {"責務":"params の interval と total_steps を確認し、保存間隔の検査結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","必須キーの存在と int（bool を除く）を確認し、満たさなければ ValueError","neo_checkpoint_interval_check の結果をそのまま返す"],"引数":{"params":"interval（int）と total_steps（int）を持つ dict。省略可。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"{\"ok\": bool, \"problems\": [str]}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須キーが無い時、または値が int でない時（bool を含む）"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（呼び出し側の dict は変更しない）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # 必須キーの存在と型を確認する（bool は int として扱わない）
    for key in _REQUIRED_INT_KEYS:
        if key not in params:
            raise ValueError("%s は必須です" % key)
        value = params[key]
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("%s は int で指定してください" % key)

    # 検査は専用の関数に任せ、その結果（新しい dict）をそのまま返す
    return neo_checkpoint_interval_check(params["interval"], params["total_steps"])
