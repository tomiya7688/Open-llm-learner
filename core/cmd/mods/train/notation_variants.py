# 表記ゆれを探し、正の表記への置き換えを提案する純粋な関数。置き換えはせず、提案の一覧だけを返す。
# {"責務":{"notation_variants":"本文の中のゆれの表記を大文字小文字を区別せず探し、正の表記への提案を返す"},
#  "処理":["表記の組と本文を検査する","各組のゆれを大文字小文字を区別せずに前から探す","見つけた位置・今の表記・正の表記を提案にする","位置の順に並べて返す"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし","通信":"なし"}}
import re


# {"責務":{"_check_pairs":"表記の組の列が (正, ゆれ) の二つ組で、正とゆれが違うことを検査する"},
#  "引数":{"pairs":"表記の組の列"},"戻り値":"検査済みの (正, ゆれ) の一覧",
#  "エラー":"列でない・二つ組でない・文字列でない・空・正とゆれが同じ場合は ValueError",
#  "副作用":"なし"}
def _check_pairs(pairs):
    # 列（list または tuple）でなければ拒否する
    if not isinstance(pairs, (list, tuple)):
        raise ValueError("pairs は (正, ゆれ) の列にしてください")
    checked = []
    for pair in pairs:
        # 二つ組（長さ 2 の list または tuple）であることを確かめる
        if not isinstance(pair, (list, tuple)) or len(pair) != 2:
            raise ValueError("表記の組は (正, ゆれ) の二つ組にしてください")
        correct, variant = pair
        if not isinstance(correct, str) or not isinstance(variant, str):
            raise ValueError("正とゆれは文字列にしてください")
        # 空の表記は本文のすべての位置に当たるため拒否する
        if correct == "" or variant == "":
            raise ValueError("正とゆれは空にできません")
        # 大文字小文字だけ違う組は同じ表記として扱い、拒否する
        if correct.casefold() == variant.casefold():
            raise ValueError("正とゆれが同じ表記になっています")
        checked.append((correct, variant))
    return checked


# {"責務":{"find_variants":"本文の中の表記ゆれを大文字小文字を区別せずに探し、正の表記への提案の一覧を返す"},
#  "処理":["表記の組と本文を検査する","各組のゆれを大文字小文字を区別せず、重ならないように探す","見つけた位置・今の表記・正の表記を提案にする","位置の順に並べて返す"],
#  "引数":{"pairs":"(正, ゆれ) の二つ組の列","text":"検査する本文（文字列）"},
#  "戻り値":"[{\"pos\", \"found\", \"suggest\"}]。pos は本文の中の位置（0 から）、found は本文の表記、suggest は正の表記",
#  "エラー":"組が二つ組でない・正とゆれが同じ・本文が文字列でない場合は ValueError",
#  "副作用":"なし（本文は書き換えない）"}
def find_variants(pairs, text):
    checked = _check_pairs(pairs)
    if not isinstance(text, str):
        raise ValueError("本文は文字列にしてください")
    suggestions = []
    for correct, variant in checked:
        # 大文字小文字を区別せずに、ゆれの出現を探す（重なる出現は一つに数える）
        for match in re.finditer(re.escape(variant), text, flags=re.IGNORECASE):
            suggestions.append({"pos": match.start(), "found": match.group(0), "suggest": correct})
    # 位置の順に並べ、同じ位置なら先に書いた組を優先する
    suggestions.sort(key=lambda item: item["pos"])
    return suggestions
