# 判断: 許容するログレベルは仕様の 4 語に固定し、大文字や別名は受け付けない。型違いは TypeError、未知の語は例外にせず problems で返す。
LOG_LEVELS = ("debug", "info", "warn", "error")


# {"責務": "ログレベルの文字列が許容される値か検査する", "処理": "level が debug info warn error のいずれかなら ok、それ以外は「未知のログレベル」を problems に入れて返す", "引数": {"level": "検査するログレベル。str"}, "戻り値": "{ok: bool, problems: list[str]} の辞書", "エラー": {"TypeError": "level が str でない"}}
def neo_log_level_check(level: str) -> dict:
    # 型を先に確認する
    if not isinstance(level, str):
        raise TypeError("level は str で指定してください")
    # 許容される語なら問題なしを返す
    if level in LOG_LEVELS:
        return {"ok": True, "problems": []}
    # 未知の語は問題として返す
    return {"ok": False, "problems": ["未知のログレベル"]}
