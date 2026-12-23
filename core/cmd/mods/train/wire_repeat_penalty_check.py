# 繰り返し罰則の検査結果（ok と problems）を、呼び出し側の規格に合わせて包む薄い層。neo 側の check_repeat_penalty を、操作（utility_repeat_penalty_check_op）の入出力の形に合わせて呼ぶ。
# {"責務":{"module":"neo_repeat_penalty_check.check_repeat_penalty を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","関数の引数名と同じキーを params から取り出し、必須キーの欠落と型違いは ValueError にする（float の引数は int も受け入れ、bool は数値として扱わない）","check_repeat_penalty() を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーが無い時、または値の型が関数の型ヒントと合わない時、または neo 側の検査で値が NaN や無限大と分かった時"}}
import inspect
import typing

from neo_repeat_penalty_check import check_repeat_penalty

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_repeat_penalty_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数。引数名と型ヒントはこの関数の宣言から読む
_TARGET = check_repeat_penalty


# {"責務":"期待する型と値が合うかを判定する","処理":["期待が float なら int と float を受け入れ、bool は拒否する","期待が int なら int だけを受け入れ、bool は拒否する","それ以外の型は isinstance で判定する"],"引数":{"expected":"型ヒントで解決した型","value":"呼び出し側が渡した値"},"戻り値":{"型":"bool","内容":"型が合えば True"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"この関数は例外を投げず、True か False を返す"}}
def _type_matches(expected, value) -> bool:
    # bool は int の部分型だが、数値の引数としては型違いにする
    if expected is float:
        # float の引数は int も受け入れる（数値として扱う）
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if expected is int:
        return isinstance(value, int) and not isinstance(value, bool)
    return isinstance(value, expected)


# {"責務":"関数の引数名と型ヒントから、params の値を取り出して検査する","処理":["引数ごとに、params に同じ名前のキーがあるか確かめる","キーが無ければ ValueError にする（既定値を持つ引数は省略可）","型ヒントがあり値の型が合わなければ ValueError にする","検査を通った値だけを新しい dict に入れる"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数へ渡す引数の dict（新しく作る）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が合わない時"}}
def _build_kwargs(params: dict) -> dict:
    # 関数の宣言から引数名と型ヒントを読む
    sig = inspect.signature(_TARGET)
    # 型ヒントが文字列になる場合に備え、解決した型を使う
    hints = typing.get_type_hints(_TARGET)
    kwargs = {}
    for name, param in sig.parameters.items():
        # キーが無い時は ValueError にする（既定値を持つ引数は省略可）
        if name not in params:
            if param.default is inspect.Parameter.empty:
                raise ValueError("必須のキーがありません: %s" % name)
            continue
        value = params[name]
        # 型ヒントがあれば、その型に合うかを確かめる
        expected = hints.get(name, inspect.Parameter.empty)
        if expected is not inspect.Parameter.empty and isinstance(expected, type):
            if not _type_matches(expected, value):
                raise ValueError(
                    "%s の型が合いません: %s を期待しましたが %s でした"
                    % (name, expected.__name__, type(value).__name__)
                )
        kwargs[name] = value
    return kwargs


# {"責務":"繰り返し罰則の検査結果を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_build_kwargs で引数を取り出し、check_repeat_penalty() を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"value（繰り返し罰則の数値）を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"check_repeat_penalty の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須キーが無い時、型が合わない時、または値が NaN や無限大の時"}}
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
