# U3101 買い物リストの集計（複数のレシピの材料をまとめる）。外部通信はしない。
import math


# {
#   "責務": {"_validate_amount": "分量が負でない有限の数かを検査する"},
#   "処理": ["bool を数として扱わないよう先に拒否する", "int と float 以外を拒否する", "NaN と無限大を拒否する", "負の数を拒否する"],
#   "引数": {"value": "検査する分量"},
#   "戻り値": {"value": "検査を通った分量（そのまま返す）"},
#   "エラー": {"ValueError": "分量が数でない、NaN・無限大・負である、bool である"}
# }
def _validate_amount(value):
    # bool は int の一種なので、数として扱わず先に拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("分量は数である必要があります")
    # NaN と無限大は合計を壊すので拒否する
    if math.isnan(value) or math.isinf(value):
        raise ValueError("分量は有限の数である必要があります")
    if value < 0:
        raise ValueError("分量は0以上である必要があります")
    return value


# {
#   "責務": {"_normalize_name": "材料名を表示用の名前と比較用のキーに分ける"},
#   "処理": ["文字列かを検査する", "前後の空白を除く", "空でないかを検査する", "大文字小文字を区別しないキーを作る"],
#   "引数": {"name": "材料名"},
#   "戻り値": {"display": "前後の空白を除いた表示用の名前", "key": "比較用のキー（casefold 済み）"},
#   "エラー": {"ValueError": "名前が文字列でない、または空である"}
# }
def _normalize_name(name):
    # 文字列以外は名前として扱えない
    if not isinstance(name, str):
        raise ValueError("材料名は文字列である必要があります")
    display = name.strip()
    # 空の名前は集計できないので拒否する
    if display == "":
        raise ValueError("材料名は空にできません")
    # 大文字小文字の違いを無視するため casefold でキーを作る
    return display, display.casefold()


# {
#   "責務": {"_validate_unit": "単位が空でない文字列かを検査する"},
#   "処理": ["文字列かを検査する", "前後の空白を除く", "空でないかを検査する"],
#   "引数": {"unit": "単位"},
#   "戻り値": {"unit": "前後の空白を除いた単位"},
#   "エラー": {"ValueError": "単位が文字列でない、または空である"}
# }
def _validate_unit(unit):
    # 文字列以外は単位として扱えない
    if not isinstance(unit, str):
        raise ValueError("単位は文字列である必要があります")
    stripped = unit.strip()
    # 単位が空だと、どの行に足すか決められない
    if stripped == "":
        raise ValueError("単位は空にできません")
    return stripped


# {
#   "責務": {"aggregate_shopping": "複数のレシピの材料を名前と単位ごとに合計し、買い物リストにする"},
#   "処理": ["recipes が列かを検査する", "各レシピが列かを検査する", "各材料が dict かと必須キーを検査する", "名前・単位・分量を検査する", "名前と単位が同じ材料の分量を合計する", "キー（名前、単位）の昇順に並べて返す"],
#   "引数": {"recipes": "レシピの列。各レシピは材料の列で、材料は name・amount・unit を持つ dict"},
#   "戻り値": {"items": "[{name, amount, unit}] を名前の昇順に並べたリスト"},
#   "エラー": {"ValueError": "recipes・レシピ・材料の型が違う、必須キーが無い、名前・単位・分量が不正"},
#   "補足": ["名前は前後の空白を除き、大文字小文字を区別しない。表示名は最初に出た綴りを使う", "単位は前後の空白を除いて比べる", "検査を全部通ってから結果を返すため、途中で拒否された時は何も返さない"]
# }
def aggregate_shopping(recipes):
    # レシピの列でなければ集計できない
    if not isinstance(recipes, (list, tuple)):
        raise ValueError("レシピは列で指定してください")
    # キーは（名前の比較用キー、単位）、値は表示名と合計
    totals = {}
    for recipe in recipes:
        # 各レシピは材料の列である必要がある
        if not isinstance(recipe, (list, tuple)):
            raise ValueError("レシピは材料の列である必要があります")
        for ingredient in recipe:
            # 材料は辞書で、必要な項目を持つ必要がある
            if not isinstance(ingredient, dict):
                raise ValueError("材料は dict である必要があります")
            if "name" not in ingredient or "amount" not in ingredient or "unit" not in ingredient:
                raise ValueError("材料には name・amount・unit が必要です")
            display, key = _normalize_name(ingredient["name"])
            unit = _validate_unit(ingredient["unit"])
            amount = _validate_amount(ingredient["amount"])
            slot = (key, unit)
            # 同じ名前と単位があれば分量を足す
            if slot in totals:
                totals[slot]["amount"] += amount
            else:
                totals[slot] = {"name": display, "amount": amount, "unit": unit}
    # 名前の昇順（比較用キー順）に並べて返す
    return [totals[slot] for slot in sorted(totals)]
