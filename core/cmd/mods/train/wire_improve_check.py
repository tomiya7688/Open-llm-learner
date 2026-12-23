# 今回の値とこれまでの最良の値を比べ、最良を更新したかを判定する操作（utility_improve_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_improve_check.improve_check を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","関数の引数名と同じキーを params から取り出し、必須キーの欠落と型違いは ValueError にする（bool は数値の型違いとして扱い、float の引数には int も受け入れる）","improve_check() を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーが無い時、または値の型が関数の型ヒントと合わない時（bool を含む）、または neo 側で負・nan・inf と判定された時"}}
import inspect
import typing

from neo_improve_check import improve_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_improve_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数。引数名と型ヒントはこの関数の宣言から読む
_TARGET = improve_check


# {"責務":"関数の型ヒントに合うかを、数値の型の規則を含めて判定する","処理":["型ヒントが float の時は int と float を受け入れる","型ヒントが int の時は int だけを受け入れる","bool は数値の型として常に拒否する","それ以外の型ヒントは isinstance で確かめる"],"引数":{"expected":"関数の型ヒント","value":"params から取り出した値"},"戻り値":{"型":"bool","内容":"型が合う時は True"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"例外は投げず、判定結果だけを返す"}}
def _type_matches(expected: type, value) -> bool:
    # bool は int の部分型だが、数値の引数としては型違いにするため先に拒否する
    if isinstance(value, bool) and expected in (int, float):
        return False
    # float の引数には int も渡せるようにする（数値として扱えるため）
    if expected is float:
        return isinstance(value, (int, float))
    return isinstance(value, expected)


# {"責務":"関数の引数名と型ヒントから、params の値を取り出して検査する","処理":["引数ごとに、params に同じ名前のキーがあるか確かめる","キーが無ければ ValueError にする","型ヒントがあり型が合わなければ ValueError にする","検査を通った値を新しい dict に入れて返す"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数へ渡す引数の dict（新しく作る）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が合わない時（bool を含む）"}}
def _build_kwargs(params: dict) -> dict:
    # 関数の宣言から引数名と型ヒントを読む
    sig = inspect.signature(_TARGET)
    # neo 側が from __future__ import annotations を使うと型ヒントが文字列になるため、解決した型を使う
    hints = typing.get_type_hints(_TARGET)
    kwargs = {}
    for name in sig.parameters:
        # キーが無い時は ValueError にする（今回の関数は全ての引数が必須）
        if name not in params:
            raise ValueError("必須のキーがありません: %s" % name)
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


# {"責務":"今回の値が最良の値を更新したかを判定し、結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_build_kwargs で引数を取り出し、improve_check() を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"current（今回の値）と best（これまでの最良の値）を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"improve_check の結果（improved と text を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須キーが無い時、型が合わない時（bool を含む）、または neo 側で負・nan・inf と判定された時"}}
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
