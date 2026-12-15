# 対訳表の整合を確かめる純粋な関数。本文の中で原語が出る箇所ごとに、同じ文の中に対訳表の訳語があるかを見る。
# {"責務":{"translation_glossary":"本文の原語の出現ごとに、訳語が対訳表どおりかを確かめる"},
#  "処理":["対訳の組と本文の形を検査する","原語の出現を前から順に探す","出現を含む文の中に訳語があるかを見る","訳語がない出現を不一致として集める","本文に出たが一度も訳語が一致しなかった原語を集める"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし","通信":"なし"}}

# 文の終わりとみなす文字（この文字の並びで箇所を区切る）
_SENTENCE_END = "\n。．.!?！？"


# {"責務":{"_check_pairs":"対訳の列が (原語, 訳語) の二つ組の列であることを検査する"},
#  "引数":{"pairs":"対訳の列"},"戻り値":"検査済みの (原語, 訳語) の一覧",
#  "エラー":"列でない・二つ組でない・原語が空・訳語が文字列でない場合は ValueError",
#  "副作用":"なし"}
def _check_pairs(pairs):
    # 列（list または tuple）でなければ拒否する
    if not isinstance(pairs, (list, tuple)):
        raise ValueError("pairs は (原語, 訳語) の列にしてください")
    checked = []
    for pair in pairs:
        # 二つ組（長さ 2 の list または tuple）であることを確かめる
        if not isinstance(pair, (list, tuple)) or len(pair) != 2:
            raise ValueError("対訳の組は (原語, 訳語) の二つ組にしてください")
        source, target = pair
        if not isinstance(source, str) or not isinstance(target, str):
            raise ValueError("原語と訳語は文字列にしてください")
        # 原語が空だと本文のすべての位置に当たるため拒否する
        if source == "":
            raise ValueError("原語は空にできません")
        checked.append((source, target))
    return checked


# {"責務":{"_segment_bounds":"位置を含む文の開始と終了（終了は含まない）を返す"},
#  "引数":{"text":"本文","start":"原語の開始位置","end":"原語の終了位置（含まない）"},
#  "戻り値":"(文の開始, 文の終了) の組",
#  "エラー":"なし",
#  "副作用":"なし"}
def _segment_bounds(text, start, end):
    # 原語より前で最後に現れる文の終わりの次を開始とする
    left = start
    while left > 0 and text[left - 1] not in _SENTENCE_END:
        left -= 1
    # 原語より後で最初に現れる文の終わりまでを終了とする
    right = end
    while right < len(text) and text[right] not in _SENTENCE_END:
        right += 1
    return left, right


# {"責務":{"check_glossary":"本文の中で原語が出る箇所ごとに、同じ文に対訳表の訳語があるかを確かめる"},
#  "処理":["対訳の組と本文を検査する","各組について原語の出現を重ならないように前から探す","出現を含む文に訳語があれば一致、なければ不一致として記録する","本文に出たが訳語が一度も一致しなかった原語を missing に入れる"],
#  "引数":{"pairs":"(原語, 訳語) の二つ組の列","text":"検査する本文（文字列）"},
#  "戻り値":"{\"mismatches\": [{\"pos\", \"source\", \"expected\"}], \"missing\": [原語の列]}。pos は本文の中の原語の位置（0 から）",
#  "エラー":"対訳の組が二つ組でない・原語が空・本文が文字列でない場合は ValueError",
#  "副作用":"なし（読み取りだけ）"}
def check_glossary(pairs, text):
    checked = _check_pairs(pairs)
    if not isinstance(text, str):
        raise ValueError("本文は文字列にしてください")
    mismatches = []
    seen_sources = []
    matched_sources = set()
    for source, target in checked:
        if source not in seen_sources:
            seen_sources.append(source)
        # 原語の出現を前から探す（重なる出現は一つに数える）
        pos = text.find(source)
        while pos != -1:
            seg_start, seg_end = _segment_bounds(text, pos, pos + len(source))
            if target in text[seg_start:seg_end]:
                matched_sources.add(source)
            else:
                mismatches.append({"pos": pos, "source": source, "expected": target})
            pos = text.find(source, pos + len(source))
    # 本文に出たが、どの訳語とも一度も一致しなかった原語を missing にする
    missing = [s for s in seen_sources if s not in matched_sources and text.find(s) != -1]
    return {"mismatches": mismatches, "missing": missing}
