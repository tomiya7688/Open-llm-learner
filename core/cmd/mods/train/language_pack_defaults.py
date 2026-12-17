# 判断: 言語パックの既定値は ja（ひらがな・カタカナ・漢字・ラテン文字・数字・記号）、en（ラテン文字・数字・記号）、code（ラテン文字・数字・記号・空白）の 3 種とし、ja と en は NFKC、code は NFC で正規化して空白を整理する（code は改行を残す）。
# 言語名の既定値の表。値は呼び出しごとに新しい辞書として返す。
_PACKS = {
    "ja": {
        "scripts": ["hiragana", "katakana", "kanji", "latin", "digit", "symbol"],
        "preprocess": {"unicode_normalize": "NFKC", "collapse_whitespace": True, "keep_newlines": False},
        "vocab_policy": "文字と語の両方を候補にする",
    },
    "en": {
        "scripts": ["latin", "digit", "symbol"],
        "preprocess": {"unicode_normalize": "NFKC", "collapse_whitespace": True, "keep_newlines": False},
        "vocab_policy": "語（単語）単位を基本にする",
    },
    "code": {
        "scripts": ["latin", "digit", "symbol", "space"],
        "preprocess": {"unicode_normalize": "NFC", "collapse_whitespace": False, "keep_newlines": True},
        "vocab_policy": "記号と識別子を別の単位で扱う",
    },
}


# {
#   "責務": {"language_pack_defaults": "言語名から既定の言語パック（文字種・前処理・語彙の方針）を返す"},
#   "処理": [
#     "言語名が文字列であることを確かめる",
#     "空の名前と未知の名前を拒否する",
#     "既定値の表から該当の言語パックを新しい辞書にコピーして返す"
#   ],
#   "引数": {"language": "言語名（ja・en・code のいずれか）"},
#   "戻り値": {
#     "language": "言語名",
#     "scripts": "使う文字種の名前の列",
#     "preprocess": "前処理の方針（unicode_normalize・collapse_whitespace・keep_newlines）",
#     "vocab_policy": "語彙の作り方の方針の文言"
#   },
#   "エラー": {
#     "TypeError": "language が文字列でない",
#     "ValueError": "language が空、または ja・en・code 以外"
#   },
#   "補足": ["返す辞書は呼び出しごとに新しく作るため、呼び出し側で変更しても表は壊れない"]
# }
def language_pack_defaults(language):
    # 型と空の入力を確かめる
    if not isinstance(language, str):
        raise TypeError("language は文字列である必要があります")
    if language == "":
        raise ValueError("language が空です")
    # 既定値の表に無い言語名は拒否する
    if language not in _PACKS:
        raise ValueError(f"未対応の言語名です: {language}")

    # 表の値を深くコピーして、表の内容が呼び出し側で変わらないようにする
    pack = _PACKS[language]
    return {
        "language": language,
        "scripts": list(pack["scripts"]),
        "preprocess": dict(pack["preprocess"]),
        "vocab_policy": pack["vocab_policy"],
    }
