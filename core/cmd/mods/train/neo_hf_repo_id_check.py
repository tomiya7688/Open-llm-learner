# 判断: 純粋関数。副作用なし。
import string

# リポジトリ ID の各部に使える文字（英数字・ハイフン・アンダースコア・ドット）
_PART_CHARS = frozenset(string.ascii_letters + string.digits + "-_.")
# 違反時に problems へ入れる文言
_PROBLEM = "リポジトリ ID の形式が違う"


# {"責務":"Hugging Face のリポジトリ ID の形を検査する","処理":"「所有者/名前」の2部に分け、各部が1字以上で英数字・ハイフン・アンダースコア・ドットだけなら ok にする。違えば problems に1件入れる","引数":"repo_id: 検査するリポジトリ ID（str）","戻り値":"ok（bool）と problems（[str]）を持つ dict","エラー":"repo_id が str でない場合 TypeError"}
def neo_hf_repo_id_check(repo_id: str) -> dict:
    # 型が違う時は判定せず TypeError にする
    if not isinstance(repo_id, str):
        raise TypeError("リポジトリ ID は str で指定してください")
    # 区切りの / で2部に分かれ、どちらも1字以上の許可文字だけであることを求める
    parts = repo_id.split("/")
    ok = len(parts) == 2 and all(p and all(ch in _PART_CHARS for ch in p) for p in parts)
    return {"ok": ok, "problems": [] if ok else [_PROBLEM]}
