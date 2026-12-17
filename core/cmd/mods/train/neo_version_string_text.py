# 判断: 未指定・None・bool・負の値は受け付けない。未指定は引数必須のため呼び出し時に TypeError となり、None は型違いとして TypeError、負の値は ValueError とする。


# {"責務": "主版と副版から表示用のバージョン文字列を作る", "処理": "主版と副版をそれぞれ 0 以上の int か検査し、「v主版.副版」の形に連結する", "引数": {"major": "主版。0 以上の int（bool 不可）", "minor": "副版。0 以上の int（bool 不可）"}, "戻り値": "「v1.2」の形の文字列", "エラー": {"TypeError": "major または minor が int でない（bool を含む）", "ValueError": "major または minor が負"}}
def version_string(major: int, minor: int) -> str:
    # 主版を先に検査し、そのあとで副版を検査する。どちらの不正も同じ規則で弾く
    _check_part("major", major)
    _check_part("minor", minor)
    # 検査を通った値だけを連結する。ここまで来れば表示が崩れる値は残っていない
    return f"v{major}.{minor}"


# {"責務": "版番号 1 つが 0 以上の int かを検査する", "処理": "bool と int 以外は TypeError、負の値は ValueError を送出する", "引数": {"name": "エラー文に出す引数名", "value": "検査する値"}, "戻り値": "なし（問題がなければ何もしない）", "エラー": {"TypeError": "int でない、または bool", "ValueError": "0 未満"}}
def _check_part(name: str, value: int) -> None:
    # bool は isinstance で int に当たるが、True を 1 として数えてしまうため明示的に除外する
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} は int で指定してください")
    # 版番号に負の値は存在しないため、型は正しくても範囲外として扱う
    # 0 は有効な版番号なので、境界は 0 を含めて判定する
    if value < 0:
        raise ValueError(f"{name} は 0 以上である必要があります")
