# 判断: 1〜65535 の外は ok を False にし範囲外の理由を problems に入れる。1〜1023 は ok を True のまま予約ポートの警告を problems に入れる。問題が無ければ problems は空の list とする。
"""TCP/UDP ポート番号の範囲と予約ポートを確かめるモジュール。外部接続・ファイル書き込み・GUI は行わない。"""

_MIN_PORT = 1
_MAX_PORT = 65535
_WELL_KNOWN_MAX = 1023


# {"責務": "ポート番号が使える範囲にあるか、予約ポートの警告があるかを確かめる", "処理": "型を検査し、範囲外なら ok を False、1〜1023 なら警告を追加して結果の dict を作る", "引数": "port: 確かめるポート番号の int", "戻り値": "{\"ok\": bool, \"problems\": [str, ...]} の dict", "エラー": "port が int でない、または bool の場合は TypeError", "補足": "problems は文字列の list で、問題が無ければ空の list"}
def check_port(port: int) -> dict:
    # bool は数値ではないので int と区別して拒否する
    if not isinstance(port, int) or isinstance(port, bool):
        raise TypeError("port は int で指定してください")

    problems = []
    # 範囲外は使えないので ok を False にする
    if port < _MIN_PORT or port > _MAX_PORT:
        problems.append("ポート番号は 1 から 65535 の範囲で指定してください")
        return {"ok": False, "problems": problems}

    # 予約ポートは使えるが、管理者権限が必要になることを警告する
    if port <= _WELL_KNOWN_MAX:
        problems.append("1 から 1023 は予約ポートです。管理者権限が必要になることがあります")
    return {"ok": True, "problems": problems}
