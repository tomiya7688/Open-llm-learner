# 判断: 空（空白のみを含む場合を含む）、60 文字超、制御文字（ord < 32 または 127）をそれぞれ問題にする。複数の問題は検査順に並べる。問題が無い時だけ ok を true にする。文字列以外は TypeError とする。
# 名前の上限文字数
MAX_LEN = 60


# {"責務": "文字が制御文字（ord < 32 または 127）かを判定する（内部用）", "処理": "文字コードを求め、0〜31 と 127 のときだけ True を返す", "引数": {"ch": "1 文字の str"}, "戻り値": "制御文字なら True、それ以外は False", "エラー": {}}
def _is_control(ch: str) -> bool:
    # 文字コードで判定する（印字できる日本語などは対象外）
    code = ord(ch)
    return code < 32 or code == 127


# {"責務": "名前が空（空白のみを含む場合を含む）かを確かめ、問題文を返す（内部用）", "処理": "前後の空白を除いて空なら問題文を作り、空でなければ None を返す", "引数": {"name": "検査する GPU の名前（str）"}, "戻り値": "問題文、または問題が無ければ None", "エラー": {}}
def _empty_problem(name: str):
    # 空白のみの名前も空として扱う
    if name.strip() == "":
        return "名前が空です"
    return None


# {"責務": "名前の文字数が上限を超えていないかを確かめ、問題文を返す（内部用）", "処理": "文字数が 60 を超えたら現在の文字数を含む問題文を作り、超えなければ None を返す", "引数": {"name": "検査する GPU の名前（str）"}, "戻り値": "問題文、または問題が無ければ None", "エラー": {}}
def _length_problem(name: str):
    # 超過した時だけ、現在の文字数を示す
    if len(name) > MAX_LEN:
        return f"名前は {MAX_LEN} 文字以内にしてください（現在 {len(name)} 文字）"
    return None


# {"責務": "GPU の名前を検査して問題の一覧を返す", "処理": "空、60 文字超、制御文字の順に確かめ、見つかった問題を文字列のリストにする", "引数": {"name": "GPU の名前（str）"}, "戻り値": "ok（問題が無い時 true）と problems（問題文のリスト）を持つ dict", "エラー": {"TypeError": "name が str でない"}}
def gpu_name_check(name: str) -> dict:
    # 型を先に確認する（文字列以外は受け付けない）
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 検査の順に問題文を集め、None は捨てる
    candidates = [_empty_problem(name), _length_problem(name)]
    problems = [p for p in candidates if p is not None]
    # 制御文字は表示が崩れるので 1 件にまとめて報告する
    if any(_is_control(ch) for ch in name):
        problems.append("名前に制御文字が含まれています")
    # 問題が 1 つも無い時だけ ok にする
    return {"ok": not problems, "problems": problems}
