# ドロップアウトの割合の検査（neo_train_dropout_check）を、呼び出し側の規格（dict で受けて dict で返す）に合わせて包む薄い層（utility_train_dropout_check_op）。
# {"責務":{"module":"neo_train_dropout_check.neo_train_dropout_check を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","関数の引数名と同じキーを params から取り出し、必須キーの欠落と型違いは ValueError にする（bool は数の型違いとして扱い、int は float の枠に入れてよい）","neo 側は型ヒントが無いため、引数の型は _DECLARED_TYPES の表で決める","neo_train_dropout_check() を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）","_DECLARED_TYPES":"型ヒントが無い引数の期待する型の表（rate は float）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーが無い時、または値の型が期待と合わない時"}}
import inspect
import typing

from neo_train_dropout_check import neo_train_dropout_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_train_dropout_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数。引数名と型ヒントはこの関数の宣言から読む
_TARGET = neo_train_dropout_check

# 型ヒントが無い引数の期待する型の表（neo 側は型ヒントを持たないため、ここで決める）
_DECLARED_TYPES = {"rate": float}


# {"責務":"数の値が期待する型に合うかを判定する","処理":["値が bool で期待が数の型の時は合わないとする","期待が float の時は int と float の両方を受け入れる","それ以外は isinstance で判定する"],"引数":{"expected":"期待する型","value":"判定する値"},"戻り値":{"型":"bool","内容":"合う時 True"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"例外は出さない"}}
def _type_matches(expected, value) -> bool:
    # bool は int の一種だが、数の引数としては型違いにする
    if isinstance(value, bool) and expected in (int, float):
        return False
    # float の枠には整数も入れてよい（数の一般的な扱い）
    if expected is float:
        return isinstance(value, (int, float))
    return isinstance(value, expected)


# {"責務":"関数の引数名と型（型ヒントまたは _DECLARED_TYPES）から、params の値を取り出して検査する","処理":["引数ごとに、params に同じ名前のキーがあるか確かめる","キーが無ければ既定値の有無で ValueError か省略を決める","型ヒントが無ければ _DECLARED_TYPES の型を使う","型が合わなければ ValueError にする"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数へ渡す引数の dict（新しく作る）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が合わない時"}}
def _build_kwargs(params: dict) -> dict:
    # 関数の宣言から引数名と型ヒントを読む
    sig = inspect.signature(_TARGET)
    # 型ヒントが文字列になる場合も解決した型を使う
    hints = typing.get_type_hints(_TARGET)
    kwargs = {}
    for name, param in sig.parameters.items():
        # キーが無い時は ValueError にする（既定値を持つ引数は省略可）
        if name not in params:
            if param.default is inspect.Parameter.empty:
                raise ValueError("必須のキーがありません: %s" % name)
            continue
        value = params[name]
        # 型ヒントが無い引数は _DECLARED_TYPES の型で確かめる
        expected = hints.get(name, _DECLARED_TYPES.get(name))
        if expected is not None and isinstance(expected, type):
            if not _type_matches(expected, value):
                raise ValueError(
                    "%s の型が合いません: %s を期待しましたが %s でした"
                    % (name, expected.__name__, type(value).__name__)
                )
        kwargs[name] = value
    return kwargs


# {"責務":"ドロップアウトの割合の検査結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_build_kwargs で引数を取り出し、neo_train_dropout_check() を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"rate（float）を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須キーが無い時、または値の型が合わない時"}}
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
