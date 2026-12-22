# 評価にかかった時間（秒）の範囲検査（neo_eval_seconds_check）を、操作の入出力の形（dict で受けて dict で返す）に合わせて包む薄い層。
# {"責務":{"module":"neo_eval_seconds_check.neo_eval_seconds_check を、操作の入出力の形に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","関数の引数名と同じキーを params から取り出し、必須キーの欠落と型違いは ValueError にする（bool は型違い、int は float に変換）","neo_eval_seconds_check() を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーが無い時、または値の型が合わない時（bool を含む）"}}
import inspect

from neo_eval_seconds_check import neo_eval_seconds_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_eval_seconds_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数。引数名はこの関数の宣言から読む（型はneo側に型ヒントが無いため下の表で定める）
_TARGET = neo_eval_seconds_check

# 引数名ごとの期待する型。float の枠には int を受け付け、float に変換して渡す
_SLOT_TYPES = {"seconds": float}


# {"責務":"関数の引数名と期待する型から、params の値を取り出して検査する","処理":["引数ごとに、params に同じ名前のキーがあるか確かめる","キーが無ければ ValueError にする","期待する型が float の時、値が bool なら ValueError、int なら float に変換する","期待する型と値の型が合わなければ ValueError にする"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数へ渡す引数の dict（新しく作る）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が合わない時（bool を含む）"}}
def _build_kwargs(params: dict) -> dict:
    # 関数の宣言から引数名を読む
    sig = inspect.signature(_TARGET)
    kwargs = {}
    for name, param in sig.parameters.items():
        # キーが無い時は ValueError にする（既定値を持つ引数は省略可）
        if name not in params:
            if param.default is inspect.Parameter.empty:
                raise ValueError("必須のキーがありません: %s" % name)
            continue
        value = params[name]
        expected = _SLOT_TYPES.get(name)
        if expected is float:
            # bool は数値として扱わず、型違いにする
            if isinstance(value, bool):
                raise ValueError("%s の型が合いません: float を期待しましたが bool でした" % name)
            # int は float として受け付ける
            if isinstance(value, int):
                value = float(value)
            if not isinstance(value, float):
                raise ValueError(
                    "%s の型が合いません: float を期待しましたが %s でした"
                    % (name, type(value).__name__)
                )
        # 新しい dict に入れるので、params の値は変更されない
        kwargs[name] = value
    return kwargs


# {"責務":"評価時間の範囲検査を行い、結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_build_kwargs で引数を取り出し、neo_eval_seconds_check() を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"seconds（評価にかかった秒数）を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_eval_seconds_check の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須キーが無い時、または値の型が合わない時（bool を含む）"}}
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
