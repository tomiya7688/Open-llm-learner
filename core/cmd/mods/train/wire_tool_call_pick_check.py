# 呼び出す道具名が許可の一覧に含まれるかの検査結果（ok と problems）を返す操作（utility_tool_call_pick_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_tool_call_pick_check.neo_tool_call_pick_check を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","関数の引数名と同じキーを params から取り出し、必須キーの欠落と型違いは ValueError にする（bool は int の型違いとして扱う。list[str] の要素が str でない時も ValueError にする）","neo_tool_call_pick_check() を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーが無い時、または値の型が関数の型ヒントと合わない時"}}
import inspect
import typing

from neo_tool_call_pick_check import neo_tool_call_pick_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_tool_call_pick_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数。引数名と型ヒントはこの関数の宣言から読む
_TARGET = neo_tool_call_pick_check


# {"責務":"型ヒントから、値の型が合うかを判定する","処理":["ヒントが list[X] などの総称型なら、外側の型（list）と要素の型（X）を確かめる","ヒントが通常の型なら isinstance で確かめる","bool は int として扱わない"],"引数":{"name":"引数名（エラー文に使う）","value":"検査する値","expected":"型ヒント（解決済み）"},"戻り値":{"型":"なし","内容":"型が合えば何もしない"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"型が合わない時"}}
def _check_type(name: str, value, expected) -> None:
    # 総称型（list[str] など）は外側の型と要素の型に分けて確かめる
    origin = typing.get_origin(expected)
    if origin is not None:
        if not isinstance(origin, type) or not isinstance(value, origin):
            raise ValueError(
                "%s の型が合いません: %s を期待しましたが %s でした"
                % (name, origin.__name__, type(value).__name__)
            )
        args = typing.get_args(expected)
        # 要素の型ヒントが一つだけ（list[X]）の時は、各要素も確かめる
        if origin is list and len(args) == 1 and isinstance(args[0], type):
            for index, item in enumerate(value):
                if not isinstance(item, args[0]):
                    raise ValueError(
                        "%s[%d] の型が合いません: %s を期待しましたが %s でした"
                        % (name, index, args[0].__name__, type(item).__name__)
                    )
        return
    # 通常の型は isinstance で確かめる。bool は int の部分型だが、整数の引数としては型違いにする
    if isinstance(expected, type):
        if expected is int and isinstance(value, bool):
            raise ValueError("%s の型が合いません: int を期待しましたが bool でした" % name)
        if not isinstance(value, expected):
            raise ValueError(
                "%s の型が合いません: %s を期待しましたが %s でした"
                % (name, expected.__name__, type(value).__name__)
            )


# {"責務":"関数の引数名と型ヒントから、params の値を取り出して検査する","処理":["引数ごとに、params に同じ名前のキーがあるか確かめる","キーが無ければ ValueError にする（既定値を持つ引数は省略可）","値があれば型ヒントに合うかを _check_type で確かめる","検査を通った値だけを新しい dict に入れる"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数へ渡す引数の dict（新しく作る）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が合わない時"}}
def _build_kwargs(params: dict) -> dict:
    # 関数の宣言から引数名と型ヒントを読む
    sig = inspect.signature(_TARGET)
    # neo 側が from __future__ import annotations を使うと型ヒントが文字列になるため、解決した型を使う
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
        if name in hints:
            _check_type(name, value, hints[name])
        kwargs[name] = value
    return kwargs


# {"責務":"道具名の許可判定の結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_build_kwargs で引数を取り出し、neo_tool_call_pick_check() を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"tool_name（str）と allowed（list[str]）を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_tool_call_pick_check の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須キーが無い時、または値の型が合わない時"}}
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
