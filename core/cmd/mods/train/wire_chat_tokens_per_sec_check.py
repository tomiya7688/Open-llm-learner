# 生成の速さが下限以上かを確かめる操作（utility_chat_tokens_per_sec_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_chat_tokens_per_sec_check.neo_chat_tokens_per_sec_check を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","関数の引数名と同じキーを params から取り出し、必須キーの欠落と型違いは ValueError にする（bool は int の型違いとして扱う）","neo_chat_tokens_per_sec_check() を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）","_ARG_TYPES":"引数名ごとの許す型（定数）。neo 側の型ヒントは float だが、neo は int も数値として受けるため (int, float) を明示する"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーが無い時、または値の型が合わない時（bool を含む）"}}
import inspect

from neo_chat_tokens_per_sec_check import neo_chat_tokens_per_sec_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_chat_tokens_per_sec_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数。引数名と既定値の有無はこの関数の宣言から読む
_TARGET = neo_chat_tokens_per_sec_check

# 引数名ごとに許す型。bool は int の部分型なので、検査で別に除外する
_ARG_TYPES = {"speed": (int, float), "minimum": (int, float)}


# {"責務":"関数の引数名と許す型から、params の値を取り出して検査する","処理":["引数ごとに、params に同じ名前のキーがあるか確かめる","キーが無ければ ValueError にする","値が bool なら型違いとして ValueError にする","値が _ARG_TYPES の型に合わなければ ValueError にする"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数へ渡す引数の dict（新しく作る）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が合わない時"}}
def _build_kwargs(params: dict) -> dict:
    # 関数の宣言から引数名を読む（既定値の無い引数は必須）
    sig = inspect.signature(_TARGET)
    kwargs = {}
    for name, param in sig.parameters.items():
        # キーが無い時は ValueError にする（既定値を持つ引数は省略可）
        if name not in params:
            if param.default is inspect.Parameter.empty:
                raise ValueError("必須のキーがありません: %s" % name)
            continue
        value = params[name]
        # bool は数値の型違いとして扱う
        if isinstance(value, bool):
            raise ValueError("%s の型が合いません: 数値を期待しましたが bool でした" % name)
        # 許す型に合わなければ型違いとして ValueError にする
        allowed = _ARG_TYPES.get(name)
        if allowed is not None and not isinstance(value, allowed):
            raise ValueError(
                "%s の型が合いません: 数値を期待しましたが %s でした"
                % (name, type(value).__name__)
            )
        kwargs[name] = value
    return kwargs


# {"責務":"生成の速さが下限以上かを確かめ、結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_build_kwargs で引数を取り出し、neo_chat_tokens_per_sec_check() を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"speed と minimum を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_chat_tokens_per_sec_check の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須キーが無い時、または値の型が合わない時。neo 側の NaN・負も ValueError"}}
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
