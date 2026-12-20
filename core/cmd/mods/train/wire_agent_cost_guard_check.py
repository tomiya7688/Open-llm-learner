# エージェントの見込みの費用が上限以下かを確かめる操作（utility_agent_cost_guard_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_agent_cost_guard_check の結果を、操作の入出力の形（dict の params で cost と limit を受け、判定の dict を返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","cost と limit が無い、または数値（bool を除く）でなければ ValueError にする","neo_agent_cost_guard_check(cost, limit) の結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"cost または limit が無い、または数値でない時"}}
from neo_agent_cost_guard_check import neo_agent_cost_guard_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_agent_cost_guard_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 必須の数値項目の名前（params に無い、または数値でない時は ValueError にする）
_REQUIRED_NUMBER_KEYS = ("cost", "limit")


# {"責務":"params から cost と limit を取り出し、数値であることを確かめる","処理":["キーが無い時は ValueError","bool と数値以外は ValueError"],"引数":{"params":"検査する dict（読むだけで変更しない）","key":"取り出すキーの名前"},"戻り値":{"型":"float または int","内容":"検査を通った値"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"キーが無い、または数値（bool を除く）でない時"}}
def _read_number(params: dict, key: str):
    # キーが無い時は、必須の項目が欠けたことを伝える
    if key not in params:
        raise ValueError("%s は必須です" % key)
    value = params[key]
    # bool は数値として扱わない（int のサブクラスのため明示的に除く）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("%s は数値で指定してください: %s" % (key, type(value).__name__))
    return value


# {"責務":"エージェントの見込みの費用が上限以下かの判定を、操作の規格で実行し、結果の dict を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","cost と limit を数値として取り出す","neo_agent_cost_guard_check(cost, limit) の結果をそのまま返す"],"引数":{"params":"cost と limit を持つ dict。省略可。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"{\"ok\": 上限以下なら True, \"problems\": 問題の一覧}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"cost または limit が無い、または数値でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # 必須の数値を取り出す（欠けている、または数値でない時はここで ValueError になる）
    cost = _read_number(params, "cost")
    limit = _read_number(params, "limit")

    # 判定は neo_agent_cost_guard_check に任せ、その結果をそのまま返す
    return neo_agent_cost_guard_check(cost, limit)
