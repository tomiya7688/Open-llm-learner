# 判断: 純粋関数。副作用なし。
import string

# 版に使える文字（英数字・ハイフン・アンダースコア・ドット・スラッシュ）
_REV_CHARS = frozenset(string.ascii_letters + string.digits + "-_./")
# 版の最大長（字数）
_REV_MAX_LEN = 100
# 違反時に problems へ入れる文言
_PROBLEM = "版の形式が違う"


# {"責務":"Hugging Face の版（リビジョン）の形を検査する","処理":"空でなく100字以下で、英数字・ハイフン・アンダースコア・ドット・スラッシュだけなら ok にする。違えば problems に1件入れる","引数":"revision: 検査する版（str）","戻り値":"ok（bool）と problems（[str]）を持つ dict","エラー":"revision が str でない場合 TypeError"}
def neo_hf_revision_check(revision: str) -> dict:
    # 型が違う時は判定せず TypeError にする
    if not isinstance(revision, str):
        raise TypeError("版は str で指定してください")
    # 空・長すぎ・許可外の文字のどれか1つでもあれば不正
    ok = 0 < len(revision) <= _REV_MAX_LEN and all(ch in _REV_CHARS for ch in revision)
    return {"ok": ok, "problems": [] if ok else [_PROBLEM]}
