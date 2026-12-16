#!/usr/bin/env python3
# 献立ごとの材料と量を一つにまとめ、同じ材料の量を足して名前順の買い物リストを作る純粋な関数。外部通信や保存はしない。
import math
from decimal import Decimal


def _to_amount(value, label):
    # {"責務":{"_to_amount":"材料の量を 0 より大きい Decimal に変換して検証する"},"処理":["bool と数値以外を弾く","小数の場合は有限な値か確かめる","Decimal に変換して 0 より大きいか確かめる"],"引数":{"value":"検証する量（数）","label":"エラー文に使う項目名"},"戻り値":{"amount":"変換した量（Decimal）"},"エラー":{"ValueError":"数値でない・有限でない・0 以下"},"副作用":{}}
    # bool は int の一種なので、量としては先に弾く
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("%sは数で指定してください: %r" % (label, value))
    if isinstance(value, float):
        # 小数は repr の文字列から Decimal にして、二進の誤差を持ち込まない
        if not math.isfinite(value):
            raise ValueError("%sは有限の数で指定してください: %r" % (label, value))
        amount = Decimal(repr(value))
    else:
        amount = Decimal(value)
    if amount <= 0:
        raise ValueError("%sは 0 より大きい数で指定してください: %r" % (label, value))
    return amount


# {"責務":{"merge_shopping":"献立ごとの材料と量を、同じ材料の量を足して名前順の買い物リストにする"},"処理":["献立の一覧が list であることを確かめる","各献立の材料を一件ずつ検証する","同じ名前の材料は単位が一致するか確かめて量を足す","材料の名前の昇順に並べて返す"],"引数":{"menus":"献立の辞書の list（各辞書は items を持ち、items は name・amount・unit を持つ材料の list）"},"戻り値":{"items":"買い物リスト（各要素は name・amount（Decimal）・unit を持つ辞書、名前の昇順）"},"エラー":{"ValueError":"一覧や材料の形式が不正・同じ材料の単位が違う"},"副作用":{},"補足":["単位の換算はしない。同じ名前で単位が違えばエラーにする","材料の名前は前後の空白を消さず、そのままの文字列で比べる","空の献立の一覧は空の list を返す"]}
def merge_shopping(menus):
    # 献立の一覧が list でなければ、順に読めないので弾く
    if not isinstance(menus, list):
        raise ValueError("献立は list で指定してください")
    # 材料の名前をキーに、量と単位をまとめる
    merged = {}
    for menu_index, menu in enumerate(menus, start=1):
        if not isinstance(menu, dict) or not isinstance(menu.get("items"), list):
            raise ValueError("%d件目の献立は items を持つ辞書で指定してください" % menu_index)
        for item in menu["items"]:
            if not isinstance(item, dict):
                raise ValueError("%d件目の献立の材料は辞書で指定してください" % menu_index)
            name = item.get("name")
            unit = item.get("unit")
            # 材料の名前は空でない文字列にする
            if not isinstance(name, str) or name.strip() == "":
                raise ValueError("材料の名前は空でない文字列で指定してください: %r" % (name,))
            if not isinstance(unit, str) or unit == "":
                raise ValueError("材料の単位は空でない文字列で指定してください: %r" % (unit,))
            amount = _to_amount(item.get("amount"), "材料の量")
            if name not in merged:
                merged[name] = {"amount": amount, "unit": unit}
                continue
            # 同じ材料でも単位が違えば、換算せずにエラーにする
            if merged[name]["unit"] != unit:
                raise ValueError("材料の単位が違います: %r（%r と %r）" % (name, merged[name]["unit"], unit))
            # 同じ材料の量を足す
            merged[name]["amount"] += amount
    # 材料の名前の昇順に並べて返す
    return [
        {"name": name, "amount": merged[name]["amount"], "unit": merged[name]["unit"]}
        for name in sorted(merged)
    ]
