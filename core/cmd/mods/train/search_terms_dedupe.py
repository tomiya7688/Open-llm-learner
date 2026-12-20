# 検索語の重複を除く純粋な関数（dedupe_search_terms）。
# 各語を search_normalize.normalize_term で正規化し、初出の順序を保って重複と空の語を除く。標準ライブラリだけを使い、ファイルや画面には関わらない。


from search_normalize import normalize_term


# {"責務":{"dedupe_search_terms":"検索語の列を正規化し、初出の順序を保って重複と空の語を除く"},
#  "処理":["入力が list か tuple であることを確かめる","各要素が str であることを確かめる","各語を normalize_term で正規化する","空になった語を除く","初めて現れた語だけを順に残す"],
#  "引数":{"terms":"検索語の列（list[str]）"},
#  "戻り値":"正規化し重複を除いた list[str]。入力が空なら空の list",
#  "フィールド":"なし",
#  "副作用":"なし（入力の list は書き換えない）",
#  "エラー":{"TypeError":"terms が list・tuple でない場合、または要素に str 以外がある場合"},
#  "補足":"要素の型は normalize_term に渡す前に確かめる。normalize_term の ValueError にはしない。"}
def dedupe_search_terms(terms: list[str]) -> list[str]:
    # 入力の列が list か tuple でなければ拒否する
    if not isinstance(terms, (list, tuple)):
        raise TypeError("terms は list[str] で指定してください")
    # 正規化の前に、すべての要素が str であることを確かめる
    for item in terms:
        if not isinstance(item, str):
            raise TypeError("terms の要素は str で指定してください")
    # 出現済みの語を記録し、初めての語だけを順に結果へ入れる
    seen = set()
    result = []
    for item in terms:
        normalized = normalize_term(item)
        # 空になった語（空白だけの入力など）は検索に使えないので除く
        if normalized == "":
            continue
        # 既に出た語は除く。初出の位置が残る
        if normalized in seen:
            continue
        seen.add(normalized)
        result.append(normalized)
    return result
