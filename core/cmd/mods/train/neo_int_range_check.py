# 判断: 下限と上限は両端を含む。下限が上限より大きい指定は検査が成り立たないので ValueError とし、値が範囲外なら problems で返す。型違い（bool を含む）は TypeError とする。
# 範囲外の値は例外にせず検査結果として返す（呼び出し側が表示や分岐を選べるようにするため）。


# {"責務": "int の値が下限以上・上限以下に収まるかを検査する", "処理": "3 引数の型と下限 ≤ 上限を確認し、範囲外の値を problems に入れて ok を決める", "引数": {"value": "検査する int", "low": "下限の int（この値を含む）", "high": "上限の int（この値を含む）。low 以上であること"}, "戻り値": "{\"ok\": 問題が無ければ True, \"problems\": 問題の説明文の list}", "エラー": {"TypeError": "引数のいずれかが int でない（bool を含む）", "ValueError": "low が high より大きい"}}
def int_range_check(value: int, low: int, high: int) -> dict:
    # 型を先に全部確認する。どの引数が悪いかを名前付きで伝えるため、名前と値の組で回す
    for name, arg in (("value", value), ("low", low), ("high", high)):
        # bool は int の一種だが、数値の範囲検査では True を 1 として扱うと誤判定になるため拒否する
        if isinstance(arg, bool) or not isinstance(arg, int):
            raise TypeError(f"{name} は int で指定してください")
    # 範囲そのものが空の指定（low > high）は、どんな値も検査を通せないので呼び出しの誤りとして扱う
    if low > high:
        raise ValueError("low は high 以下である必要があります")
    problems = []
    # 下限は含むので、value < low の時だけ未満とする
    if value < low:
        problems.append(f"value {value} は下限 {low} 未満です")
    # 上限も含むので、value > high の時だけ超過とする
    if value > high:
        problems.append(f"value {value} は上限 {high} を超えています")
    # low ≤ high が保証されているため、上の二つは同時には成り立たない
    return {"ok": not problems, "problems": problems}
