# 判断: 純粋関数。副作用なし。

# 違反時に problems へ入れる文言
_PROBLEM = "パスが外へ出る"


# {"責務":"保存先の相対パスが外へ出ないかを検査する","処理":"区切り（/ と \\ の両方）で分け、「..」の要素がなく先頭が / でなければ ok にする。違えば problems に1件入れる","引数":"rel_path: 検査する保存先の相対パス（str）","戻り値":"ok（bool）と problems（[str]）を持つ dict","エラー":"rel_path が str でない場合 TypeError"}
def neo_path_traversal_check(rel_path: str) -> dict:
    # 型が違う時は判定せず TypeError にする
    if not isinstance(rel_path, str):
        raise TypeError("保存先の相対パスは str で指定してください")
    # 区切りを / にそろえてから、先頭の / と「..」の要素を見る
    normalized = rel_path.replace("\\", "/")
    ok = not normalized.startswith("/") and ".." not in normalized.split("/")
    return {"ok": ok, "problems": [] if ok else [_PROBLEM]}
