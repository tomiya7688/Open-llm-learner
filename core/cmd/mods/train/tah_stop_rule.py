#!/usr/bin/env python3
# TAH の生成の停止判定。終了記号か最大長かで、生成を止めるかを決める。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: 優先順位は「終了記号」を先にし、同時に最大長へ達した時も reason は「終了記号」とする
# 判断: last_token は直前に生成した ID を別の引数として受け取り、generated_tokens の末尾とは照合しない
# 判断: 終了の ID の集合は set か frozenset に限る（順序に意味を持たせないため）
# 判断: 継続の時の reason は「継続」とする

# {"責務":{"_check_id":"トークン ID が 0 以上の整数（bool 不可）かを確かめる"},
#  "引数":{"value":"確かめる値","name":"引数名（エラー文用）"},
#  "戻り値":"なし（不正なら例外）",
#  "エラー":["整数でない（bool を含む）時は TypeError","0 未満の時は ValueError"],
#  "補足":["トークン ID は負にならないものとする"]}
def _check_id(value, name):
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("%s の要素はトークン ID（整数）で指定してください" % name)
    if value < 0:
        raise ValueError("%s の要素は 0 以上のトークン ID で指定してください" % name)


# {"責務":{"should_stop":"生成を止めるか、止める理由を判定する"},
#  "処理":["各引数の型と範囲を確かめる","直前のトークンが終了の ID なら「終了記号」で止める","生成数が最大長以上なら「最大長」で止める","どちらでもなければ止めない"],
#  "引数":{"generated_tokens":"生成済みのトークン ID の列","max_new_tokens":"生成の最大数（1 以上の整数）","end_token_ids":"終了の ID の集合（空でもよい）","last_token":"直前に生成した ID（まだ無ければ None）"},
#  "戻り値":{"stop":"止めるなら True、続けるなら False","reason":"終了記号、最大長、継続のいずれか"},
#  "エラー":["generated_tokens が列でない、max_new_tokens が整数でない、end_token_ids が集合でない、ID が整数でない時は TypeError","max_new_tokens が 1 未満、ID が負の時は ValueError"],
#  "副作用":"なし",
#  "補足":["生成数は generated_tokens の長さで数える"]}
def should_stop(generated_tokens, max_new_tokens, end_token_ids, last_token):
    if not isinstance(generated_tokens, (list, tuple)):
        raise TypeError("generated_tokens はトークン ID の列（list または tuple）で指定してください")
    for token in generated_tokens:
        _check_id(token, "generated_tokens")
    if isinstance(max_new_tokens, bool) or not isinstance(max_new_tokens, int):
        raise TypeError("max_new_tokens は整数で指定してください")
    if max_new_tokens < 1:
        raise ValueError("max_new_tokens は 1 以上の整数で指定してください")
    if not isinstance(end_token_ids, (set, frozenset)):
        raise TypeError("end_token_ids は集合（set または frozenset）で指定してください")
    for token in end_token_ids:
        _check_id(token, "end_token_ids")
    if last_token is not None:
        _check_id(last_token, "last_token")

    # 終了記号は最大長より先に判定する
    if last_token is not None and last_token in end_token_ids:
        return {"stop": True, "reason": "終了記号"}
    if len(generated_tokens) >= max_new_tokens:
        return {"stop": True, "reason": "最大長"}
    return {"stop": False, "reason": "継続"}
