# タグ一覧の検査（neo_tag_list_check）を、操作の入出力の形（dict で受けて dict で返す）に合わせて包む薄い層。
# {"責務":{"module":"neo_tag_list_check.neo_tag_list_check を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","関数の引数名と同じキーを params から取り出し、必須キーの欠落と型違いは ValueError にする（bool は list の型違いとして扱う）","要素の型（str）は関数の型ヒントに無いので、_ELEMENT_TYPES の宣言表で確かめ、違えば ValueError にする","neo_tag_list_check() を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーが無い時、または値の型が関数の型ヒントと合わない時、または要素の型が宣言表と合わない時"}}
import inspect
import typing

from neo_tag_list_check import neo_tag_list_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_tag_list_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数。引数名と型ヒントはこの関数の宣言から読む
_TARGET = neo_tag_list_check

# 型ヒントでは表せない要素の型の宣言表（引数名 → 要素の型）。neo 側は要素が str でない時に TypeError を出すが、操作の規格では ValueError にそろえる
_ELEMENT_TYPES = {"tags": str}


# {"責務":"関数の引数名と型ヒントから、params の値を取り出して検査する","処理":["引数ごとに、params に同じ名前のキーがあるか確かめる","キーが無ければ ValueError にする","型ヒントが list なのに値が bool の時は、型違いとして ValueError にする","型ヒントがあり値が一致しなければ ValueError にする","宣言表に要素の型があれば、list の各要素がその型か確かめ、違えば ValueError にする"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数へ渡す引数の dict（新しく作る）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が合わない時、または要素の型が合わない時"}}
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
        expected = hints.get(name, inspect.Parameter.empty)
        if expected is not inspect.Parameter.empty and isinstance(expected, type):
            # bool は int の部分型だが、list の引数としては型違いにする（bool 同様に型の部分関係を明示する）
            if expected is list and isinstance(value, bool):
                raise ValueError("%s の型が合いません: list を期待しましたが bool でした" % name)
            if not isinstance(value, expected):
                raise ValueError(
                    "%s の型が合いません: %s を期待しましたが %s でした"
                    % (name, expected.__name__, type(value).__name__)
                )
        # 宣言表に要素の型があれば、各要素を確かめる
        element_type = _ELEMENT_TYPES.get(name)
        if element_type is not None and isinstance(value, list):
            for index, item in enumerate(value):
                if not isinstance(item, element_type):
                    raise ValueError(
                        "%s[%d] の型が合いません: %s を期待しましたが %s でした"
                        % (name, index, element_type.__name__, type(item).__name__)
                    )
        kwargs[name] = value
    return kwargs


# {"責務":"タグ一覧の検査結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_build_kwargs で引数を取り出し、neo_tag_list_check() を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"tags（str の list）を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_tag_list_check の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須キーが無い時、または値の型が合わない時"}}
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
