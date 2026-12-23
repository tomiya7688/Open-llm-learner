# マニフェストに必須キーが揃っているかの検査（ok と missing）を、呼び出し側の規格（dict で受けて dict で返す）に合わせて包む薄い層。
# {"責務":{"module":"neo_manifest_key_check.manifest_key_check を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","関数の引数名と同じキーを params から取り出し、必須キーの欠落と型違いは ValueError にする","required_keys の要素が str でない時は ValueError にする","manifest_key_check() を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーが無い時、または値の型が関数の型ヒントと合わない時、または required_keys に str でない要素がある時"}}
import inspect
import typing

from neo_manifest_key_check import manifest_key_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_manifest_key_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数。引数名と型ヒントはこの関数の宣言から読む
_TARGET = manifest_key_check


# {"責務":"関数の引数名と型ヒントから、params の値を取り出して検査する","処理":["引数ごとに、params に同じ名前のキーがあるか確かめる","キーが無く既定値も無ければ ValueError にする","型ヒントがあり値の型が合わなければ ValueError にする","型ヒントが int なのに値が bool の時は、型違いとして ValueError にする"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数へ渡す引数の dict（新しく作る）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が合わない時"}}
def _build_kwargs(params: dict) -> dict:
    # 関数の宣言から引数名と型ヒントを読む
    sig = inspect.signature(_TARGET)
    # 型ヒントが文字列になっていても解決できるように、解決した型を使う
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
            # bool は int の部分型だが、整数の引数としては型違いにする
            if expected is int and isinstance(value, bool):
                raise ValueError("%s の型が合いません: int を期待しましたが bool でした" % name)
            if not isinstance(value, expected):
                raise ValueError(
                    "%s の型が合いません: %s を期待しましたが %s でした"
                    % (name, expected.__name__, type(value).__name__)
                )
        kwargs[name] = value
    return kwargs


# {"責務":"必須キーの一覧の要素が全て str かを確かめる","処理":["required_keys が list の時、各要素が str かを順に確かめる","str でない要素があれば ValueError にする"],"引数":{"required_keys":"検査する必須キーの list（読むだけ）"},"戻り値":{"型":"なし","内容":"問題が無ければ何もしない"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"str でない要素が含まれる時"}}
def _check_key_elements(required_keys) -> None:
    # list 以外は _build_kwargs の型検査で既に弾かれているため、ここでは list だけを見る
    if not isinstance(required_keys, list):
        return
    for key in required_keys:
        if not isinstance(key, str):
            raise ValueError("required_keys の要素は str にしてください: %s" % type(key).__name__)


# {"責務":"マニフェストの必須キーの検査結果（ok と missing）を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_build_kwargs で引数を取り出し、required_keys の要素を確かめる","manifest_key_check() を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"required_keys（str の list）と manifest（dict）を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"manifest_key_check の結果（ok と missing を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須キーが無い時、または値の型が合わない時、または required_keys に str でない要素がある時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # 呼び出し用の引数は新しい dict に作り、params 自体は変更しない
    kwargs = _build_kwargs(params)
    _check_key_elements(kwargs.get("required_keys"))
    result = _TARGET(**kwargs)

    # 戻り値が dict なら、そのまま返す
    if isinstance(result, dict):
        return result
    # dict 以外は {"result": 戻り値} に包む
    return {"result": result}
