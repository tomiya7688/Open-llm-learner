# neo_eval_gap_check の操作ラッパー（utility_eval_gap_check_op）。
# 最良との差（gap）を検査する関数を、操作の規格（dict で受けて dict で返す）に合わせて包む薄い層。
# 判断: 純粋関数の包み。副作用なし。
# {"責務":{"module":"neo_eval_gap_check.neo_eval_gap_check を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","関数の引数名と同じキーを params から取り出し、必須キーの欠落と型違いは ValueError にする（bool は数値の型違いとして扱い、int は float の枠に受け入れる）","neo_eval_gap_check() を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キー（gap）が無い時、または値の型が関数の型ヒントと合わない時"}}
import inspect
import typing

from neo_eval_gap_check import neo_eval_gap_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_eval_gap_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数。引数名と型ヒントはこの関数の宣言から読む
_TARGET = neo_eval_gap_check


# {"責務":"引数の型ヒントに、値の型が合うかを確かめる","処理":["型ヒントが float で値が int（bool を除く）の時は受け入れる","型ヒントが int で値が bool の時は型違いにする","それ以外は isinstance で確かめ、合わなければ型違いにする"],"引数":{"name":"引数名","expected":"型ヒント（type）","value":"呼び出し側の値"},"戻り値":{"型":"None","内容":"合えば何もしない"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"型が合わない時"}}
def _check_type(name: str, expected: type, value) -> None:
    # 数値の枠（float）に整数を渡すことは許す。ただし bool は整数としても扱わない
    if expected is float and isinstance(value, int) and not isinstance(value, bool):
        return
    # bool は int の部分型だが、整数の引数としては型違いにする
    if expected is int and isinstance(value, bool):
        raise ValueError("%s の型が合いません: int を期待しましたが bool でした" % name)
    if not isinstance(value, expected):
        raise ValueError(
            "%s の型が合いません: %s を期待しましたが %s でした"
            % (name, expected.__name__, type(value).__name__)
        )


# {"責務":"関数の引数名と型ヒントから、params の値を取り出して検査する","処理":["引数ごとに、params に同じ名前のキーがあるか確かめる","キーが無ければ ValueError にする（既定値を持つ引数は省略可）","型ヒントがあれば _check_type で型を確かめる","検査を通った値だけを新しい dict に入れる"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数へ渡す引数の dict（新しく作る）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が合わない時"}}
def _build_kwargs(params: dict) -> dict:
    # 関数の宣言から引数名と型ヒントを読む
    sig = inspect.signature(_TARGET)
    # 型ヒントが文字列になる場合があるため、解決した型を使う
    hints = typing.get_type_hints(_TARGET)
    kwargs = {}
    for name, param in sig.parameters.items():
        # キーが無い時は ValueError にする（既定値を持つ引数は省略可）
        if name not in params:
            if param.default is inspect.Parameter.empty:
                raise ValueError("必須のキーがありません: %s" % name)
            continue
        value = params[name]
        # 型ヒントが型（type）なら、その型に合うかを確かめる
        expected = hints.get(name, inspect.Parameter.empty)
        if expected is not inspect.Parameter.empty and isinstance(expected, type):
            _check_type(name, expected, value)
        kwargs[name] = value
    return kwargs


# {"責務":"差の検査結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_build_kwargs で引数を取り出し、neo_eval_gap_check() を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"gap（最良との差の数値）を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_eval_gap_check の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須キー（gap）が無い時、または値の型が合わない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（必須キーが無いので ValueError になる）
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
