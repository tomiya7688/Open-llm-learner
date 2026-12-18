# 判断: 純粋関数。副作用なし。

# 名前の最大文字数（これを超えると不合格）
_MAX_LENGTH = 80

# {"責務":"データセットの名前が空白だけでなく 80 文字以下かを検査する","処理":"str か確かめ、空白だけ（空文字を含む）なら問題を記録し、80 文字を超えたら問題を記録する。問題がなければ合格にする","引数":{"name":"データセットの名前（str）"},"戻り値":"{\"ok\": bool, \"problems\": list} の辞書","エラー":{"TypeError":"name が str でない"}}
def neo_data_name_check(name: str) -> dict:
    # 型を先に確かめる
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    problems = []
    # 空白だけの名前は使えない
    if name.strip() == "":
        problems.append("名前が空白だけ")
    # 上限を超えた名前は使えない
    if len(name) > _MAX_LENGTH:
        problems.append("名前が 80 文字を超えている")
    return {"ok": not problems, "problems": problems}
