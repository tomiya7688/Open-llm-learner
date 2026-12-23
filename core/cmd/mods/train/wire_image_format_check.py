# 画像の形式が許可の集まりに入っているかを判定する操作（utility_image_format_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_image_format_check.image_format_check を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","関数の引数名と同じキーを params から取り出し、必須キーの欠落と型違いは ValueError にする（bool は int の型違いとして扱う）","image_format_check() を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーが無い時、または値の型が関数の型ヒントと合わない時"}}
import inspect
import typing

from neo_image_format_check import image_format_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_image_format_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数。引数名と型ヒントはこの関数の宣言から読む
_TARGET = image_format_check

# 型ヒントが無い引数の型。neo 側の TypeError を、この層では ValueError にそろえるために使う
_EXTRA_TYPES = {"allowed": (list, tuple, set, frozenset)}

# 集まりの要素に求める型（allowed の要素は str のみ）
_ITEM_TYPES = {"allowed": str}


# {"責務":"引数の期待する型を、型ヒントか _EXTRA_TYPES から決める","処理":["型ヒントが型なら、それを返す","型ヒントが無ければ _EXTRA_TYPES を見て、あれば返す","どちらも無ければ None を返す（型を確かめない）"],"引数":{"name":"引数名","hints":"typing.get_type_hints の結果の dict"},"戻り値":{"型":"type・tuple・None","内容":"期待する型。確かめない時は None"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"例外は出さない"}}
def _expected_type(name, hints):
    # 型ヒントを優先する
    expected = hints.get(name, inspect.Parameter.empty)
    if expected is not inspect.Parameter.empty and isinstance(expected, type):
        return expected
    # 型ヒントが無い引数は補助の表を見る
    return _EXTRA_TYPES.get(name)


# {"責務":"関数の引数名と型ヒントから、params の値を取り出して検査する","処理":["引数ごとに、params に同じ名前のキーがあるか確かめる","キーが無ければ ValueError にする","期待する型があれば、型が合うか確かめる（int に bool を渡した時も ValueError）","集まりの要素に型の決まりがあれば、要素ごとに確かめる"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数へ渡す引数の dict（新しく作る）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が合わない時"}}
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
        expected = _expected_type(name, hints)
        if expected is not None:
            # bool は int の部分型だが、整数の引数としては型違いにする
            if expected is int and isinstance(value, bool):
                raise ValueError("%s の型が合いません: int を期待しましたが bool でした" % name)
            if not isinstance(value, expected):
                raise ValueError(
                    "%s の型が合いません: 期待する型と %s が違います" % (name, type(value).__name__)
                )
        # 集まりの要素の型を確かめる（要素が無い空の集まりは通す）
        item_type = _ITEM_TYPES.get(name)
        if item_type is not None:
            for item in value:
                if not isinstance(item, item_type):
                    raise ValueError("%s の要素の型が合いません: %s を期待しました" % (name, item_type.__name__))
        kwargs[name] = value
    return kwargs


# {"責務":"画像の形式の検査結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_build_kwargs で引数を取り出し、image_format_check() を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"fmt（str）と allowed（集まり）を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"image_format_check の結果（ok と problems を持つ dict）、または {\"result\": 値}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須キーが無い時、型が合わない時、または fmt が png・jpg・webp 以外の時"}}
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
