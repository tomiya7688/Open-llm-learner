# 既定の組み立ての検査結果（ok と problems）を、表示用の一行ずつの文字列の一覧にする純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。
# 判断: 形が違う時（キーが無い、ok が bool でない、problems が list でない、問題が str でない）は ValueError にする。result 自体が辞書でない時だけ TypeError にする
# 判断: ok が True なのに問題があるか、ok が False なのに問題が無い時は、矛盾として ValueError にする
# 判断: 問題の説明は空や改行を含めない（一行ずつ表示するため）。違反は ValueError にする

from __future__ import annotations


# {"責務":"既定の組み立ての検査結果を、表示用の一行ずつの文字列の一覧にする",
#  "処理":["result が辞書か確かめる","ok と problems が揃い、形が正しいか確かめる","ok と problems の組み合わせが矛盾しないか確かめる","ok なら「検査: 問題なし」を 1 行返す","ok でなければ問題を 1 行ずつ「検査: 問題: 説明」にする"],
#  "引数":{"result":"キー ok（bool）と problems（str の list）を持つ辞書"},
#  "戻り値":{"lines":"表示用の文字列の一覧。ok なら 1 行、そうでなければ問題の数だけの行"},
#  "副作用":"なし（引数の result は変えない）",
#  "エラー":{"TypeError":"result が辞書でない時","ValueError":"ok や problems が無い時、ok が bool でない時、problems が list でない時、問題が str でなく空か改行を含む時、または ok と問題の有無が矛盾する時"},
#  "補足":["問題が無く ok が True なら「検査: 問題なし」だけを返す"]}
def check_lines(result: dict) -> list:
    # 検査結果は辞書で受け取る
    if not isinstance(result, dict):
        raise TypeError("result は dict で指定してください")

    # ok は bool で必ず与えられている必要がある
    if "ok" not in result:
        raise ValueError("result に ok がありません")
    ok = result["ok"]
    if not isinstance(ok, bool):
        raise ValueError("ok は bool で指定してください")

    # 問題は str の list で与えられている必要がある
    if "problems" not in result:
        raise ValueError("result に problems がありません")
    problems = result["problems"]
    if not isinstance(problems, list):
        raise ValueError("problems は list で指定してください")
    for problem in problems:
        if not isinstance(problem, str):
            raise ValueError("問題の説明は str で指定してください")
        if problem.strip() == "" or "\n" in problem or "\r" in problem:
            raise ValueError("問題の説明は空でなく一行で指定してください")

    # ok と問題の有無が食い違う結果は受け付けない
    if ok and problems:
        raise ValueError("ok が True なのに問題があります")
    if not ok and not problems:
        raise ValueError("ok が False なのに問題がありません")

    # 問題が無ければ一行だけ返す。あれば問題を 1 行ずつ返す
    if ok:
        return ["検査: 問題なし"]
    return ["検査: 問題: " + problem for problem in problems]
