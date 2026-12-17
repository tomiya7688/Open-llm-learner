# 判断: dim と heads は 1 以上の int とし、dim が heads で割り切れることを求める。heads が 1 未満のときは割り切れ判定を行わず、範囲違反だけを報告する（ゼロ除算を避けるため）。
"""隠れ次元 dim と注意機構のヘッド数 heads の組み合わせを検査するモジュール。外部接続・ファイル書き込み・GUI は行わない。"""


# {"責務": "隠れ次元とヘッド数の組み合わせが仕様に合うかを検査する", "処理": "型を検査し、dim と heads がそれぞれ 1 以上かを確かめ、両方が 1 以上のときだけ dim が heads で割り切れるかを確かめる", "引数": "dim: 隠れ次元（int）、heads: ヘッド数（int）", "戻り値": "キー ok（bool）と problems（問題文の list）を持つ dict", "エラー": "dim または heads が bool または int 以外の場合は TypeError。値の違反は例外にせず problems に入れる"}
def check_dim(dim: int, heads: int) -> dict:
    # bool は整数として扱わず、int 以外は拒否する
    if isinstance(dim, bool) or not isinstance(dim, int):
        raise TypeError("dim は int で指定してください")
    if isinstance(heads, bool) or not isinstance(heads, int):
        raise TypeError("heads は int で指定してください")

    problems = []

    # 各値が 1 以上かを確かめる
    if dim < 1:
        problems.append(f"dim は 1 以上にしてください: {dim}")
    if heads < 1:
        problems.append(f"heads は 1 以上にしてください: {heads}")

    # heads が 1 以上のときだけ割り切れるかを確かめる（0 で割ることを避ける）
    if heads >= 1 and dim % heads != 0:
        problems.append(f"dim が heads で割り切れません: {dim} % {heads} = {dim % heads}")

    return {"ok": len(problems) == 0, "problems": problems}
