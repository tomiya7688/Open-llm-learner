# 判断: プロフィール名の検査は文字数（1〜32 文字）とスラッシュの有無だけにする。前後の空白は除去せず、そのまま数える。

# {"責務": "プロフィール名が使える形かを検査する", "処理": "文字数が 1 以上 32 以下か、スラッシュを含まないかを確かめ、問題の一覧を作る", "引数": {"name": "プロフィール名。str"}, "戻り値": "ok（真偽値）と problems（問題の文字列の一覧）を持つ dict", "エラー": {"TypeError": "name が str でない"}}
def neo_profile_name_text(name: str) -> dict:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    problems = []
    # 文字数の範囲を確認する（1 以上 32 以下）
    if len(name) < 1 or len(name) > 32:
        problems.append("名前は 1 文字以上 32 文字以下にしてください")
    # スラッシュを含まないことを確認する
    if "/" in name:
        problems.append("名前にスラッシュは使えません")
    return {"ok": not problems, "problems": problems}
