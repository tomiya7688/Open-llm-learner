# フォルダ名が空でなく 64 文字以下かを確かめる操作（utility_chat_folder_name_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_chat_folder_name_check.neo_chat_folder_name_check を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","_ARG_TYPES の引数名と同じキーを params から取り出し、必須キーの欠落と型違いは ValueError にする","neo_chat_folder_name_check() を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーが無い時、または値の型が _ARG_TYPES と合わない時"}}
from neo_chat_folder_name_check import neo_chat_folder_name_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_chat_folder_name_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数。neo_chat_folder_name_check は型ヒントが無いため、引数名と型をここで明示する
_ARG_TYPES = {"name": str}

# 呼び出す関数の本体
_TARGET = neo_chat_folder_name_check


# {"責務":"_ARG_TYPES に従って params から引数を取り出し、型を検査する","処理":["_ARG_TYPES の引数ごとに、params に同じ名前のキーがあるか確かめる","キーが無ければ ValueError にする","値の型が _ARG_TYPES と一致しなければ ValueError にする"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数へ渡す引数の dict（新しく作る）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が合わない時"}}
def _build_kwargs(params: dict) -> dict:
    kwargs = {}
    for name, expected in _ARG_TYPES.items():
        # キーが無い時は必須なので ValueError にする
        if name not in params:
            raise ValueError("必須のキーがありません: %s" % name)
        value = params[name]
        # 型が合わなければ ValueError にする（bool は int として扱わない）
        if not isinstance(value, expected):
            raise ValueError(
                "%s の型が合いません: %s を期待しましたが %s でした"
                % (name, expected.__name__, type(value).__name__)
            )
        kwargs[name] = value
    return kwargs


# {"責務":"フォルダ名の検査を行い、結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_build_kwargs で引数を取り出し、neo_chat_folder_name_check() を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"name（str）を持つ dict か省略。変更しない"},"戻り値":{"型":"dict","内容":"neo_chat_folder_name_check の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須キーが無い時、または型が合わない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # 呼び出し用の引数は新しい dict に作り、params 自体は変更しない
    kwargs = _build_kwargs(params)
    result = _TARGET(**kwargs)

    # 戻り値が dict なら、そのまま返す
    if isinstance(result, dict):
        return result
    # dict 以外は {"result": 戻り値} に包む
    return {"result": result}
