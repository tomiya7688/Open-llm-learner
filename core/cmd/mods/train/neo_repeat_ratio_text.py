# 判断: 重複割合は整数の計算だけで求め、小数の誤差を避けるため切り捨てにする。空の一覧は割合が定まらないため ValueError とする。
# {"責務": "トークン一覧の重複割合を日本語の一行にする", "処理": "総数と種類数から (総数−種類数)×100 を総数で整数切捨てした割合を求め、「重複 NN%」の形で返す", "引数": {"tokens": "トークンの一覧。空でない list[str]"}, "戻り値": "「重複 NN%」の形の文字列", "エラー": {"TypeError": "tokens が list でない、または要素が str でない", "ValueError": "tokens が空"}}
def neo_repeat_ratio_text(tokens: list[str]) -> str:
    # 型を先に確認する
    if not isinstance(tokens, list):
        raise TypeError("tokens は list で指定してください")
    for token in tokens:
        if not isinstance(token, str):
            raise TypeError("tokens の要素は str で指定してください")
    # 空の一覧では割合を求められない
    if not tokens:
        raise ValueError("tokens は空でない必要があります")
    # 小数を使わず整数で切り捨てる
    total = len(tokens)
    kinds = len(set(tokens))
    percent = (total - kinds) * 100 // total
    return f"重複 {percent}%"
