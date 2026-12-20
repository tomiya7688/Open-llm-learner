# チェックポイントの保存容量が空き容量に収まるかを確かめる操作（utility_ckpt_disk_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_ckpt_disk_check.neo_ckpt_disk_check を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","関数の引数名と同じキーを params から取り出し、必須キーの欠落と型違いは ValueError にする（bool は数値の型違いとして扱う）","neo_ckpt_disk_check() を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーが無い時、または値の型が _ARG_TYPES と合わない時（bool を含む）"}}
import inspect

from neo_ckpt_disk_check import neo_ckpt_disk_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_ckpt_disk_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数。引数名と既定値はこの関数の宣言から読む
_TARGET = neo_ckpt_disk_check

# 引数ごとに許容する型。size_gb と free_gb は型ヒントが float だが、整数も数値として受けるため、ここで明示する
_ARG_TYPES = {
    "size_gb": (int, float),
    "count": (int,),
    "free_gb": (int, float),
}


# {"責務":"関数の引数名と _ARG_TYPES から、params の値を取り出して検査する","処理":["引数ごとに、params に同じ名前のキーがあるか確かめる","キーが無ければ既定値の有無を見て、無い時は ValueError にする","値が bool なら型違いとして ValueError にする","値が _ARG_TYPES の型に合わなければ ValueError にする"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数へ渡す引数の dict（新しく作る）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が合わない時"}}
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
        # bool は int の部分型だが、数値の引数としては型違いにする
        if isinstance(value, bool):
            raise ValueError("%s の型が合いません: bool は受け付けません" % name)
        # 許容する型に合うかを確かめる
        allowed = _ARG_TYPES.get(name)
        if allowed is not None and not isinstance(value, allowed):
            raise ValueError(
                "%s の型が合いません: %s を期待しましたが %s でした"
                % (name, "/".join(t.__name__ for t in allowed), type(value).__name__)
            )
        kwargs[name] = value
    return kwargs


# {"責務":"保存容量が空き容量に収まるかを確かめ、結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_build_kwargs で引数を取り出し、neo_ckpt_disk_check() を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"size_gb・count・free_gb を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_ckpt_disk_check の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須キーが無い時、または値の型が合わない時"}}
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
