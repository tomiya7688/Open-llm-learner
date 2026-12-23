# 段ボール一覧（箱順と部屋順）の操作（utility_moving_boxes_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"moving_boxes.box_listing を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が dict でなければ TypeError にする","rows が無い時と list でない時は ValueError にする","box_listing() を呼んでその戻り値（by_box・by_room を持つ dict）を返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"rows が無い時、list でない時、または行の中身が不正な時（box_listing の検査）"}}
from moving_boxes import box_listing

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_moving_boxes_op"


# {"責務":"params から rows を取り出し、list であることを確かめる","処理":["rows キーが無ければ ValueError にする","rows が list でなければ ValueError にする","rows を返す"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"list","内容":"段ボールの行の list（中身の検査は box_listing に任せる）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"rows が無い時、または list でない時"}}
def _read_rows(params: dict) -> list:
    # 必須キー rows の欠落は日本語のエラーにする
    if "rows" not in params:
        raise ValueError("必須のキーがありません: rows")
    rows = params["rows"]
    # 一覧でない時は型違いとして拒否する（bool や文字列も含む）
    if not isinstance(rows, list):
        raise ValueError("rows は list で指定してください: %s でした" % type(rows).__name__)
    return rows


# {"責務":"段ボールの一覧を箱順と部屋順に並べ直し、結果を dict で返す","処理":["params が dict でなければ TypeError にする","_read_rows で rows を取り出して検査する","box_listing() を呼び、その戻り値を返す"],"引数":{"params":"rows（box・room・contents を持つ dict の list）を持つ dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"{\"by_box\": 箱番号順の行の list, \"by_room\": {部屋名: [箱番号, ...]}}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"rows が無い時、list でない時、または行・項目が不正・重複する時"}}
def run(params: dict) -> dict:
    # params は必ず dict にする（None や list は呼び出し側の誤り）
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)
    rows = _read_rows(params)
    # 並べ直しと行の検査は moving_boxes 側で行う
    return box_listing(rows)
