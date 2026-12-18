# 判断: 純粋関数。副作用なし。
# Hugging Face トークンの形（hf_ で始まり、後ろが英数字 20 字以上）だけを確かめる（U9122）。
# 表示や記録はしない。問題の文言にもトークンの値は含めない。

import re

_PREFIX = "hf_"
_BODY_PATTERN = re.compile(r"[A-Za-z0-9]{20,}")


# {"責務":"トークンが hf_ で始まり、後ろが英数字 20 字以上かを確かめる","処理":["型を確かめる","hf_ で始まるかを見る","hf_ より後ろが英数字 20 字以上かを見る","違えば問題の文言を一つ入れる"],"引数":"token: トークン（str）","戻り値":"{ok: 形が正しければ true, problems: 問題の文言の一覧}","エラー":"str でない時は TypeError"}
def neo_hf_token_shape_check_u9122(token):
    # 文字列以外は型違いとして拒否する（bool も含む）
    if isinstance(token, bool) or not isinstance(token, str):
        raise TypeError("トークンは str で指定してください")
    problems = []
    # 後ろの部分は ASCII の英数字だけを許し、全体が一致することを求める
    if not token.startswith(_PREFIX) or _BODY_PATTERN.fullmatch(token[len(_PREFIX):]) is None:
        problems.append("トークンの形式が違う")
    return {"ok": not problems, "problems": problems}
