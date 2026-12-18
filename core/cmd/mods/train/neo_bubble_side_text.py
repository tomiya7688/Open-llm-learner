# 判断: 吹き出しの位置は役割ごとに固定し、対応表にない役割は推測せず ValueError にする。
_SIDES = {"user": "右", "assistant": "左", "system": "中央"}


# {"責務": "発言の役割に応じた吹き出しの表示位置を日本語で返す", "処理": "user・assistant・system を「右」「左」「中央」に対応づける", "引数": {"role": "発言の役割。user・assistant・system のいずれか"}, "戻り値": "表示位置の日本語の一語", "エラー": {"TypeError": "role が str でない", "ValueError": "対応表にない役割"}}
def bubble_side_text(role: str) -> str:
    # 型を先に確認する
    if not isinstance(role, str):
        raise TypeError("role は str で指定してください")
    # 対応表にない役割は拒否する
    if role not in _SIDES:
        raise ValueError("未対応の役割です")
    return _SIDES[role]
