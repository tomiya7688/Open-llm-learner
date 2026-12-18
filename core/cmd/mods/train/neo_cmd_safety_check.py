# 判断: コマンド文字列の危険な記号は部分一致で検出する。記号が 1 つでもあれば「危険な記号」を 1 件だけ problems に入れる。型違いは TypeError とする。

# 検出対象の記号（セミコロン、連結の && 、パイプ、バッククォート）
_DANGER_SYMBOLS = (";", "&&", "|", "`")


# {"責務": "コマンド文字列に危険な記号が含まれないかを判定する", "処理": "セミコロン、&&、パイプ、バッククォートのいずれかが含まれるかを確認し、含まれれば「危険な記号」を problems に入れる", "引数": {"cmd": "判定するコマンド文字列（str）"}, "戻り値": "ok と problems を持つ辞書。含まれなければ ok が true で problems は空、含まれれば ok が false で problems に「危険な記号」を入れる", "エラー": {"TypeError": "cmd が str でない"}}
def neo_cmd_safety_check(cmd: str) -> dict:
    # 型を先に確認する（str 以外は受け付けない）
    if not isinstance(cmd, str):
        raise TypeError("cmd は str で指定してください")
    # 危険な記号が 1 つでも含まれるかを確認する
    for symbol in _DANGER_SYMBOLS:
        if symbol in cmd:
            return {"ok": False, "problems": ["危険な記号"]}
    return {"ok": True, "problems": []}
