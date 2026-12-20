# 判断: 純粋関数。副作用なし。
# Hugging Face トークンの入力欄に出す表示文字列を作る。
# 空の時は「未設定」、値があれば neo_hf_token_mask_text で隠した形を返す。

from neo_hf_token_mask_text import neo_hf_token_mask_text

_UNSET_LABEL = "未設定"


# {"責務":"トークン入力欄に出す表示文字列を作る","処理":["None か空文字なら「未設定」を返す","それ以外は neo_hf_token_mask_text で隠した文字列を返す"],"引数":"token: トークン（str または None）","戻り値":"表示用の文字列（str）","エラー":"str でも None でもない時は neo_hf_token_mask_text と同じく TypeError"}
def neo_hf_token_display(token):
    # 未入力（None）と空文字は同じく「未設定」として扱う
    if token is None or token == "":
        return _UNSET_LABEL
    # 値がある時は伏字化を neo_hf_token_mask_text に任せ、型の検査もそこで行う
    return neo_hf_token_mask_text(token)
