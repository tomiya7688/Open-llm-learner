# エージェントの一時停止の確認（utility_agent_pause_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_agent_pause_check の結果を、操作の入出力の形（params の reason を受けて dict で返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","reason が無い・str でない時は ValueError にする","neo_agent_pause_check(reason) の結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"reason が無い、または str でない時"}}
from neo_agent_pause_check import neo_agent_pause_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_agent_pause_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"エージェントの一時停止理由を確かめ、その結果の dict を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","reason が無い・str でなければ ValueError","neo_agent_pause_check(reason) の結果を返す"],"引数":{"params":"reason（str）を持つ dict か省略。params は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_agent_pause_check の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"reason が無い、または str でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # reason は必須の str。無い・str でない時は値の誤りとして ValueError にする
    if "reason" not in params or not isinstance(params["reason"], str):
        raise ValueError("reason は必須の str にしてください")

    # 判定は neo_agent_pause_check に任せ、その dict をそのまま返す
    return neo_agent_pause_check(params["reason"])
