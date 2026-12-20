# 完了手順数の割合を確かめる操作（utility_agent_done_ratio_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_agent_done_ratio_check の判定を、操作の入出力の形（params の dict を受けて判定結果の dict を返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","params の done と total を取り出し、どちらも int（bool を除く）であることを確かめる","neo_agent_done_ratio_check(done, total) の結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"done または total が無い、または int でない時"}}
from neo_agent_done_ratio_check import neo_agent_done_ratio_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_agent_done_ratio_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"完了手順数と全体手順数を params から取り出し、判定結果を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","done と total が無い、または int（bool を除く）でなければ ValueError","neo_agent_done_ratio_check(done, total) の結果を返す"],"引数":{"params":"キー done（int）と total（int）を持つ dict。省略可。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"{\"ok\": bool, \"problems\": [str]}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"done または total が無い、または int でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（呼び出し側の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # done と total は必須で、bool を除く int でなければならない
    for key in ("done", "total"):
        if key not in params:
            raise ValueError("params に %s がありません" % key)
        value = params[key]
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("%s は int で指定してください: %s" % (key, type(value).__name__))

    # 判定は neo_agent_done_ratio_check に任せ、その結果をそのまま返す
    return neo_agent_done_ratio_check(params["done"], params["total"])
