# 判断: 退避モードは gpu・cpu・disk の 3 種だけを受け付け、表示名に変換する。大文字・前後の空白は別の値として扱い、ValueError にする。


# 退避モード名から表示名への対応表
_MODE_TEXT = {"gpu": "GPU", "cpu": "CPU", "disk": "ディスク退避"}


# {"責務": "退避モード名を日本語の表示名にする", "処理": "mode を対応表で探し、表示名を返す。対応表にない文字列は ValueError にする", "引数": {"mode": "退避モード。gpu・cpu・disk のいずれかの str"}, "戻り値": "表示名（「GPU」「CPU」「ディスク退避」のいずれか）", "エラー": {"TypeError": "mode が str でない", "ValueError": "gpu・cpu・disk 以外の文字列"}}
def neo_offload_mode_text(mode: str) -> str:
    # 型を先に確認する
    if not isinstance(mode, str):
        raise TypeError("mode は str で指定してください")
    # 対応表にない値は拒否する
    if mode not in _MODE_TEXT:
        raise ValueError("mode は gpu・cpu・disk のいずれかである必要があります")
    return _MODE_TEXT[mode]
