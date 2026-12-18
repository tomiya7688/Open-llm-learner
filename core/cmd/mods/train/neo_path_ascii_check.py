# 判断: 純粋関数。副作用なし。
import string

# 保存先の名前に使える文字（英数字・ハイフン・アンダースコア・ドット・スラッシュ）
_NAME_CHARS = frozenset(string.ascii_letters + string.digits + "-_./")
# 保存先の名前の最大長（字数）
_NAME_MAX_LEN = 260
# 違反時に problems へ入れる文言
_PROBLEM = "保存先の名前が不正"


# {"責務":"保存先の名前が許可文字だけで成り立つかを検査する","処理":"空でなく260字以下で、英数字・ハイフン・アンダースコア・ドット・スラッシュだけなら ok にする。違えば problems に1件入れる","引数":"name: 検査する保存先の名前（str）","戻り値":"ok（bool）と problems（[str]）を持つ dict","エラー":"name が str でない場合 TypeError"}
def neo_path_ascii_check(name: str) -> dict:
    # 型が違う時は判定せず TypeError にする
    if not isinstance(name, str):
        raise TypeError("保存先の名前は str で指定してください")
    # 空・長すぎ・許可外の文字のどれか1つでもあれば不正
    ok = 0 < len(name) <= _NAME_MAX_LEN and all(ch in _NAME_CHARS for ch in name)
    return {"ok": ok, "problems": [] if ok else [_PROBLEM]}
