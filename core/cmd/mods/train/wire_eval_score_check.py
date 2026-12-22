# 評価の点数（float）が 0.0 以上 100.0 以下かを検査する操作（utility_eval_score_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_eval_score_check.neo_eval_score_check を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","関数の引数名と同じキーを params から取り出し、必須キーの欠落と型違いは ValueError にする（bool は数値の型違いとして扱い、int は float に変換する）","neo_eval_score_check() を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーが無い時、または値の型が合わない時（bool を含む）"}}
from neo_eval_score_check import neo_eval_score_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_eval_score_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数。neo 側には型ヒントが無いため、引数の型はここで宣言する
_TARGET = neo_eval_score_check

# 引数名と、受け付ける型の対応（neo の docstring の「score: float」に合わせる）
_SLOT_TYPES = {"score": float}


# {"責務":"引数名と型の対応から、params の値を取り出して検査する","処理":["_SLOT_TYPES の引数ごとに、params に同じ名前のキーがあるか確かめる","キーが無ければ ValueError にする","値が bool なら型違いとして ValueError にする","値が int なら float に変換し、float でなければ ValueError にする"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数へ渡す引数の dict（新しく作る）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が合わない時"}}
def _build_kwargs(params: dict) -> dict:
    kwargs = {}
    for name, expected in _SLOT_TYPES.items():
        # キーが無い時は ValueError にする
        if name not in params:
            raise ValueError("必須のキーがありません: %s" % name)
        value = params[name]
        # bool は int の部分型だが、数値の引数としては型違いにする
        if isinstance(value, bool):
            raise ValueError("%s の型が合いません: %s を期待しましたが bool でした" % (name, expected.__name__))
        # int は float の引数として受け入れ、float に変換する
        if expected is float and isinstance(value, int):
            value = float(value)
        if not isinstance(value, expected):
            raise ValueError(
                "%s の型が合いません: %s を期待しましたが %s でした"
                % (name, expected.__name__, type(value).__name__)
            )
        kwargs[name] = value
    return kwargs


# {"責務":"点数が範囲内かを検査し、結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_build_kwargs で引数を取り出し、neo_eval_score_check() を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"score（数値）を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_eval_score_check の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時、または neo 側が float 以外を受けた時","ValueError":"必須キーが無い時、または値の型が合わない時（bool を含む）"}}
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
