#!/usr/bin/env python3
# 言語パック（辞書）の列を一つに統合する純粋な関数（言語特化の学習の準備）。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: 同じキーで値が違う場合は、列の先に現れたパックの値を残し、後の値は conflicts に記録する
# 判断: 値の比較は == で行い、同じ値の重複は衝突として数えない

# {"責務":{"language_pack_merge":"言語パックの列を統合し、同じキーで値が違う箇所を列挙する"},
#  "処理":["入力が列か確かめる","空の列はエラーにする","各パックが辞書か確かめる","先頭から順に読み、未登録のキーは残す","登録済みのキーと値が違えば、先の値を残して衝突に記録する"],
#  "引数":{"packs":"統合する言語パック（辞書）の列"},
#  "戻り値":{"merged":"統合後の辞書","conflicts":"衝突の列（各要素は key・kept・dropped を持つ辞書）"},
#  "副作用":"引数の辞書を書き換えない（新しい辞書を作って返す）",
#  "エラー":{"TypeError":"packs が列でない、または要素が辞書でないとき","ValueError":"packs が空の列のとき"},
#  "補足":["衝突の kept は残した値、dropped は捨てた値"]}
def language_pack_merge(packs):
    if not isinstance(packs, (list, tuple)):
        raise TypeError("packs は言語パックの列で指定してください")
    if len(packs) == 0:
        raise ValueError("packs は空の列にできません")

    # 各パックが辞書かを先に確かめ、途中で壊れた入力が混ざらないようにする
    for pack in packs:
        if not isinstance(pack, dict):
            raise TypeError("言語パックは辞書で指定してください")

    merged = {}
    conflicts = []
    for pack in packs:
        for key, value in pack.items():
            # 未登録のキーは、そのまま統合結果に残す
            if key not in merged:
                merged[key] = value
                continue
            # 同じキーで値が違う箇所は、先の値を残して衝突として記録する
            if merged[key] != value:
                conflicts.append({"key": key, "kept": merged[key], "dropped": value})

    return {"merged": merged, "conflicts": conflicts}
