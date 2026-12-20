# XML・HTML のタグの対応検査（utility_xml_tag_balance_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"xml_tag_balance.xml_tag_balance の結果を、操作の入出力の形（params の text を読み、判定の dict を返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","params に text が無い、または文字列でなければ ValueError にする","xml_tag_balance(text) を呼び、結果が dict ならそのまま返す。dict でなければ {\"result\": 結果} で包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし","引数":"呼び出し元の params は読むだけで変更しない"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"params に text が無い、または text が文字列でない時"}}
from xml_tag_balance import xml_tag_balance

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_xml_tag_balance_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"XML・HTML のタグの対応を検査し、判定の結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","text が無い、または文字列でなければ ValueError","xml_tag_balance(text) の結果を dict として返す（dict でなければ result で包む）"],"引数":{"params":"text を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"xml_tag_balance の判定結果の dict、または {\"result\": 結果}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"text が無い、または文字列でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # text は必須の文字列。無い・文字列でない時は呼び出し側の誤りとして ValueError にする
    if "text" not in params:
        raise ValueError("params に text を指定してください")
    text = params["text"]
    if not isinstance(text, str):
        raise ValueError("text は文字列で指定してください: %s" % type(text).__name__)

    # 検査の結果は新しい値として返し、呼び出し側の params は変更しない
    result = xml_tag_balance(text)
    if isinstance(result, dict):
        return result
    return {"result": result}
