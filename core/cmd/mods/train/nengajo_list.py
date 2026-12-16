"""年賀状の宛名の一覧を作る純粋な関数（U4204）。

喪中の人を除き、宛名の順に並べる。外部への通信・保存はしない。
"""

# 受け付ける季節の名前。設計書に無い季節は推測せず拒否する
SUPPORTED_SEASONS = ("年賀",)

# {
#   "責務": { "nengajo_list": "名簿から年賀状を出す人の宛名を、喪中の人を除いて宛名の順に返す" },
#   "処理": [
#     "seasonが対応している季節か確かめる",
#     "名簿の各行の名前と喪中の印を検証する",
#     "喪中でない人だけを残す",
#     "名前の順に並べて名前の一覧を返す"
#   ],
#   "引数": {
#     "people": "{name, mourning} の辞書の一覧。nameは空でない文字列、mourningは真偽値",
#     "season": "季節の名前。現在は「年賀」だけを受け付ける"
#   },
#   "戻り値": { "names": "出す人の名前（文字列）のlist。宛名の順" },
#   "エラー": {
#     "ValueError": "季節が未対応、名簿の行の形式が不正、名前が空、または喪中の印が真偽値でない"
#   },
#   "補足": [
#     "宛名の順は名前の文字列の昇順（コードポイント順）とする。読み仮名は入力にないため使わない",
#     "同じ名前が複数あれば、そのまま複数件返す"
#   ]
# }
def nengajo_list(people, season):
    # 季節が対応している名前か確かめる
    if season not in SUPPORTED_SEASONS:
        raise ValueError(f"対応していない季節です: {season!r}")
    # 名簿の一覧の型を確かめる
    if not isinstance(people, (list, tuple)):
        raise ValueError("people は一覧で指定してください")
    # 各行を検証して、喪中でない人の名前だけ集める
    names = []
    for person in people:
        name, mourning = _check_person(person)
        # 喪中の人には年賀状を出さない
        if not mourning:
            names.append(name)
    # 宛名の順に並べて返す
    return sorted(names)


# {
#   "責務": { "_check_person": "名簿の一行を検証して名前と喪中の印を返す" },
#   "処理": [
#     "辞書であることと必要なキーがあることを確かめる",
#     "名前が空でない文字列か確かめる",
#     "喪中の印が真偽値か確かめる"
#   ],
#   "引数": { "person": "{name, mourning} の辞書" },
#   "戻り値": { "pair": "（名前, 喪中の印）の組" },
#   "エラー": { "ValueError": "キーの欠け・名前が空・喪中の印が真偽値でない" },
#   "補足": []
# }
def _check_person(person):
    # 辞書と必要なキーを確かめる
    if not isinstance(person, dict) or not {"name", "mourning"} <= set(person):
        raise ValueError("people の各行は name と mourning を持つ辞書で指定してください")
    # 名前は空でない文字列にする
    name = person["name"]
    if not isinstance(name, str) or not name.strip():
        raise ValueError("name は空でない文字列で指定してください")
    # 喪中の印は真偽値にする（文字列の"no"などを推測で解釈しない）
    mourning = person["mourning"]
    if not isinstance(mourning, bool):
        raise ValueError("mourning は真偽値で指定してください")
    return name, mourning
