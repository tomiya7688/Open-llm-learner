# 判断: 純粋関数。副作用なし。
import re


# 許される文字は英数字・ハイフン・ドット・コロン・スラッシュだけ（ASCII に限る）
_MODEL_ID_PATTERN = re.compile(r"[A-Za-z0-9.:/\-]+")


# {"責務": "モデルの識別名の形式を確かめる", "処理": "str 型を確認し、1〜128 字で英数字・ハイフン・ドット・コロン・スラッシュだけなら ok、違えば problems に理由を入れる", "引数": {"model_id": "モデルの識別名（str）"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]}", "エラー": {"TypeError": "model_id が str でない（bool を含む）"}}
def neo_openai_model_id_check(model_id: str) -> dict:
    # 型を先に確認する（str 以外は受け付けない）
    if isinstance(model_id, bool) or not isinstance(model_id, str):
        raise TypeError("model_id は str で指定してください")
    # 長さと文字種を確認する（空文字と 128 字超は形式違い）
    if 1 <= len(model_id) <= 128 and _MODEL_ID_PATTERN.fullmatch(model_id):
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["識別名の形式が違う"]}
