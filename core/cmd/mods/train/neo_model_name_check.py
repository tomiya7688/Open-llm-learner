# 判断: 空文字は「空」の問題だけを返し、20 文字超・英数字と - _ 以外の文字（空白、記号、非 ASCII）はそれぞれ 1 件の問題として返し、例外にしない。
"""モデル名の形を検査する純粋関数。"""

import re

# 許可する文字（ASCII の英数字、ハイフン、アンダースコア）
_ALLOWED_PATTERN = re.compile(r"[A-Za-z0-9_-]+")
# 名前の最大文字数
_MAX_LENGTH = 20


# {
#   "責務": "モデル名が空でなく、20 文字以内で、英数字と - _ だけから成るかを検査する",
#   "処理": "空なら空の問題だけを返す。空でなければ長さと許可文字を個別に検査し、問題の文を list に集める",
#   "引数": {
#     "name": "検査するモデル名（str）"
#   },
#   "戻り値": "{\"ok\": bool, \"problems\": [問題の文 str, ...]}。problems が空なら ok は true",
#   "エラー": {
#     "TypeError": "name が str でない（bool を含む）。形の問題は例外にせず problems に入れる"
#   },
#   "補足": "文字数は Python の str の長さ（文字数）で数える"
# }
def check_model_name(name: str) -> dict:
    # 型を先に検査する
    if not isinstance(name, str):
        raise TypeError("name は str である必要があります")

    problems = []
    # 空の場合は他の検査をしても意味がないので、空の問題だけを返す
    if name == "":
        problems.append("空です")
        return {"ok": False, "problems": problems}

    # 長さを検査する
    if len(name) > _MAX_LENGTH:
        problems.append("20 文字を超えています")

    # 許可文字だけから成るかを検査する
    if _ALLOWED_PATTERN.fullmatch(name) is None:
        problems.append("英数字、-、_ 以外の文字が含まれています")

    return {"ok": not problems, "problems": problems}
