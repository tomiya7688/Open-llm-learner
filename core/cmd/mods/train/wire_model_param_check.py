# モデルのパラメータ数が上限以下かを検査する操作（utility_model_param_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_model_param_check の入出力を、操作の形（dict で受けて ok と problems を持つ dict で返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","params[\"params\"] と params[\"limit\"] が int（bool 除く）であることを確かめ、無い・int でなければ ValueError にする","neo_model_param_check(params[\"params\"], params[\"limit\"]) を呼び、その結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"params[\"params\"] または params[\"limit\"] が無い、または int（bool 除く）でない時"}}
from neo_model_param_check import neo_model_param_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_model_param_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"モデルのパラメータ数と上限を取り出し、neo_model_param_check の結果を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","params[\"params\"] と params[\"limit\"] を必須の int（bool 除く）として確かめる","neo_model_param_check の結果（ok と problems を持つ dict）をそのまま返す"],"引数":{"params":"キー params と limit を持つ dict。両方とも int（bool 除く）。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"{\"ok\": bool, \"problems\": list}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"params[\"params\"] または params[\"limit\"] が無い、または int（bool 除く）でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（呼び出し側の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # 必須の2つの値を取り出し、無い・int でない時は ValueError にする（bool は int として扱わない）
    for key in ("params", "limit"):
        if key not in params:
            raise ValueError("%s が必要です" % key)
        value = params[key]
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("%s は int で指定してください" % key)

    # 検査結果は neo_model_param_check が新しい dict として返すため、そのまま返す
    return neo_model_param_check(params["params"], params["limit"])
