# 判断: 未指定（None）や空は TypeError とし、int 以外（float、bool を含む）も TypeError とする。負の値は ok=False の problems で返し、text は空文字にする。0 は有効な「スワップ 0 MB」として扱う。
# 表示する単位。画面の文言と合わせるため定数にしている
UNIT = "MB"


# {"責務": "スワップ使用量の値が int であるかを判定する", "処理": "bool を除く int かどうかを確認する", "引数": {"value": "判定する値"}, "戻り値": "なし（型が違えば例外を送出する）", "エラー": {"TypeError": "value が int でない、または bool の場合"}}
def _require_int(value) -> None:
    # bool は int のサブクラスなので、整数として扱う前に明示的に除外する
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("swap_mb は int で指定してください")


# {"責務": "スワップ使用量を検査し、表示用の文字列を返す", "処理": "型を確認し、負の値なら problems を入れて text を空にする。0 以上なら 3 桁区切りの MB 表示を作る", "引数": {"swap_mb": "スワップ使用量（MB）。0 以上の int"}, "戻り値": {"ok": "問題がなければ True", "problems": "問題の日本語説明のリスト（問題がなければ空）", "text": "「スワップ 512 MB」の形の文字列。問題がある時は空文字"}, "エラー": {"TypeError": "swap_mb が int でない（float、bool を含む）、または None の場合"}}
def check_swap_mb(swap_mb: int) -> dict:
    _require_int(swap_mb)
    # 負の値はメモリ量として成り立たないため、表示せずに問題として返す
    if swap_mb < 0:
        message = "スワップ使用量は 0 以上の MB で指定してください"
        return {"ok": False, "problems": [message], "text": ""}
    # 桁区切りの , を付けて大きな値も読みやすくする（1234 は 1,234 になる）
    text = f"スワップ {swap_mb:,} {UNIT}"
    return {"ok": True, "problems": [], "text": text}
