# 判断: 純粋関数の配線。副作用なし。
# neo_hf_token_display を params 経由で呼ぶ運用の入口（utility_hf_token_display_op）。

from hf_token_display import neo_hf_token_display

OP_NAME = "utility_hf_token_display_op"


# {"責務":"params の token から表示用文字列を作り、display キーの dict で返す","処理":["params が dict か検査し、違えば TypeError","token キーが無ければ ValueError","neo_hf_token_display(params[\"token\"]) の結果を取り出す","{\"display\": 結果} を返す。params は変更しない"],"引数":"params: token キーを持つ dict","戻り値":"{\"display\": 表示用文字列} の dict","副作用":"なし（params は読むだけで変更しない）","エラー":"params が dict でない時は TypeError、token キーが無い時は ValueError。token の型違いは neo_hf_token_display 経由で TypeError","補足":"OP_NAME は運用側が op を識別する名前"}
def run(params: dict) -> dict:
    # 入力は dict に限る。それ以外は配線の前で弾く
    if not isinstance(params, dict):
        raise TypeError("params は dict である必要があります")
    # 必須キー token の欠落は値を推測せず ValueError にする
    if "token" not in params:
        raise ValueError("params に token キーがありません")
    # 元の params を書き換えず、表示用の値だけ作って返す
    display = neo_hf_token_display(params["token"])
    return {"display": display}
