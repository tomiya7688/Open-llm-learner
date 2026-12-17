# 判断: 未指定（None）や文字列などの非整数は TypeError、float も電力上限としては受け付けず TypeError とする。bool も数値として扱わず TypeError とする。10〜1000 ワットの外は ok=False の problems で返す。上下限の値そのものは範囲内とする。
# 電力上限の下限（ワット）。これより小さい値は機器を制御できないため不可とする
MIN_WATTS = 10
# 電力上限の上限（ワット）。これを超える値は想定する機器の範囲外とする
MAX_WATTS = 1000


# {"責務": "電力上限の値が int であるかを判定する", "処理": "bool を除く int かどうかを確認する", "引数": {"watts": "判定する値"}, "戻り値": "なし（型が違えば例外を送出する）", "エラー": {"TypeError": "watts が int でない、または bool の場合"}}
def _require_int(watts) -> None:
    # bool は int のサブクラスなので、整数として扱う前に明示的に除外する
    if isinstance(watts, bool) or not isinstance(watts, int):
        raise TypeError("watts は int で指定してください")


# {"責務": "電力上限を検査し、範囲内かどうかを返す", "処理": "型を確認し、MIN_WATTS 未満または MAX_WATTS 超過なら problems に理由を入れる。上下限ちょうどは範囲内にする", "引数": {"watts": "電力上限（ワット）。10 以上 1000 以下の int"}, "戻り値": {"ok": "問題がなければ True", "problems": "問題の日本語説明のリスト（問題がなければ空）"}, "エラー": {"TypeError": "watts が int でない（float、bool を含む）、または None の場合"}}
def check_power_limit(watts: int) -> dict:
    _require_int(watts)
    problems = []
    # 上下限ちょうどの値は許容する（MIN_WATTS と MAX_WATTS を含む閉区間で判定する）
    if watts < MIN_WATTS:
        problems.append(f"電力上限は {MIN_WATTS} W 以上である必要があります")
    if watts > MAX_WATTS:
        problems.append(f"電力上限は {MAX_WATTS} W 以下である必要があります")
    # 問題が一つもなければ ok とし、問題があれば理由を添えて ok=False を返す
    return {"ok": not problems, "problems": problems}
