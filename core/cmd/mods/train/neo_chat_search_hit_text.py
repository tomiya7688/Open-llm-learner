# 判断: 純粋関数。副作用なし。
# {"責務":"会話検索の件数と語から、検索結果の一行説明を作る","処理":"hit_count と word の型と範囲を確認し、0 件なら「見つからない」、1 件以上なら件数を入れた文を作る","引数":{"hit_count":"検索の件数。0 以上の int","word":"検索した語。空でない str"},"戻り値":"「語」は N 件、または「語」は見つからない の str","エラー":{"TypeError":"hit_count が int でない（bool を含む）、または word が str でない","ValueError":"hit_count が負、または word が空"}}
def chat_search_hit_text(hit_count: int, word: str) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(hit_count, bool) or not isinstance(hit_count, int):
        raise TypeError("hit_count は int で指定してください")
    if not isinstance(word, str):
        raise TypeError("word は str で指定してください")
    # 範囲と空の語を確認する
    if hit_count < 0:
        raise ValueError("hit_count は 0 以上である必要があります")
    if word.strip() == "":
        raise ValueError("word は空でない必要があります")
    # 0 件なら見つからないと書き、1 件以上なら件数を書く
    if hit_count == 0:
        return f"「{word}」は見つからない"
    return f"「{word}」は {hit_count} 件"
