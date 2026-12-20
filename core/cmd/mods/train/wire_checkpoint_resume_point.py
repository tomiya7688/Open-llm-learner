# 再開地点の選択（utility_checkpoint_resume_point_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_checkpoint_plan.resume_point の結果を、操作の入出力の形（dict で受けて resume を持つ dict で返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","checkpoints と wanted_step が無い・型が違う時は ValueError にする","resume_point(checkpoints, wanted_step) を呼び、その結果を resume として返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"checkpoints が無い・list でない、wanted_step が無い・int でない（bool を除く）時"}}
from neo_checkpoint_plan import resume_point

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_checkpoint_resume_point_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"チェックポイントの一覧と希望の step から、再開地点を選び resume を持つ dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","checkpoints が無い・list でない時は ValueError","wanted_step が無い・int でない（bool を除く）時は ValueError","resume_point() の結果を {\"resume\": 結果} で包む"],"引数":{"params":"checkpoints（list）と wanted_step（int）を持つ dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"{\"resume\": 再開地点の step。無ければ None}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"checkpoints / wanted_step が無い、または型が違う時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # 必須の checkpoints が無い、または list でない時は値を選べないので止める
    if "checkpoints" not in params:
        raise ValueError("params に checkpoints を指定してください")
    checkpoints = params["checkpoints"]
    if not isinstance(checkpoints, list):
        raise ValueError("checkpoints は list で指定してください")

    # 必須の wanted_step が無い、または int でない時（bool は除く）も止める
    if "wanted_step" not in params:
        raise ValueError("params に wanted_step を指定してください")
    wanted_step = params["wanted_step"]
    if not isinstance(wanted_step, int) or isinstance(wanted_step, bool):
        raise ValueError("wanted_step は int で指定してください")

    # 再開地点の選択は resume_point に任せ、結果を resume として包む（呼び出し側の list は変更しない）
    return {"resume": resume_point(checkpoints, wanted_step)}
