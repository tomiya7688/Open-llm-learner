# 判断: 向きの表示は asc と desc の 2 種だけを対象にする。型違い（bool を含む）は TypeError、未知の値は ValueError とする。

_LABELS = {"asc": "昇順", "desc": "降順"}


# {"責務": "並び順の向きを日本語の表示名にする", "処理": "direction が asc なら「昇順」、desc なら「降順」を返す", "引数": {"direction": "並び順の向き。asc または desc の str"}, "戻り値": "表示用の文字列（昇順 または 降順）", "エラー": {"TypeError": "direction が str でない", "ValueError": "asc と desc 以外の値"}}
def neo_order_dir_text(direction: str) -> str:
    # 型を先に確認する
    if not isinstance(direction, str):
        raise TypeError("direction は str で指定してください")
    # 対応表にない値は未知として扱う
    if direction not in _LABELS:
        raise ValueError("direction は asc か desc で指定してください")
    return _LABELS[direction]
