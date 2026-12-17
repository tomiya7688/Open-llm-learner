# Neo の実行計画の結果を、利用者に示す日本語の行の一覧にする純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリと同じフォルダの neo_error_text のみ。
# 判断: 行は「資源の階層」「層の並び」の 2 行を必ず先頭に置く
# 判断: 計画が成り立たない時は、各問題の符号を neo_error_text.explain で説明文にする。知らない符号（説明文が無い文）は「問題: <元の文>」とする
# 判断: 計画が成り立つ時は、配置の層の数（VRAM・RAM・ストレージ）と歩数の見積もりを 1 行ずつ出す
# 判断: 必須キーは config・ok・problems・placement・budget の 5 つとし、欠けていれば ValueError にする

from __future__ import annotations

from neo_error_text import explain

# 判断: 計画の辞書に必ず含むキーの一覧
REQUIRED_KEYS = ("config", "ok", "problems", "placement", "budget")


# {"責務":{"_count_of":"配置の辞書から、資源の層の数を求める"},
#  "処理":["placement が辞書で、キーがあるか確かめる","キーの値が配列か確かめる","配列の要素数を返す"],
#  "引数":{"placement":"VRAM・RAM・ストレージの配列を持つ辞書","key":"数えるキー（vram・ram・storage のどれか）"},
#  "戻り値":{"count":"その資源に置く層の数"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"placement が辞書でない時、または値が配列でない時","ValueError":"キーが無い時"},
#  "補足":["配列の中身（層の添字）は使わず、数だけを数える"]}
def _count_of(placement: dict, key: str) -> int:
    # 配置は辞書で受け取る
    if not isinstance(placement, dict):
        raise TypeError("placement は辞書で指定してください")
    if key not in placement:
        raise ValueError("placement に " + key + " がありません")

    # 層の一覧は配列で、その要素数が層の数
    layers = placement[key]
    if not isinstance(layers, list):
        raise TypeError("placement の " + key + " は配列で指定してください")
    return len(layers)


# {"責務":{"report_lines":"実行計画の結果から、利用者に示す日本語の行の一覧を作る"},
#  "処理":["plan が辞書で、必須キーが揃っているか確かめる","config の tier と layers を行にする","ok が False なら問題を説明文にして並べる","ok が True なら配置の層の数と歩数の見積もりを行にする"],
#  "引数":{"plan":"neo_plan_pipeline.run_plan の戻り値"},
#  "戻り値":{"lines":"表示する日本語の行の配列（先頭から順に表示する）"},
#  "副作用":"なし（引数の plan は変えない）",
#  "エラー":{"TypeError":"plan が辞書でない時、config が辞書でない時、ok が bool でない時、problems が配列でない時、または問題が文字列でない時","ValueError":"必須キーや、表示に必要なキーが無い時"},
#  "補足":["問題が 0 件で ok が False の時は、先頭の 2 行だけを返す"]}
def report_lines(plan: dict) -> list[str]:
    # 計画は辞書で、必須キーが揃っている必要がある
    if not isinstance(plan, dict):
        raise TypeError("plan は辞書で指定してください")
    missing = [key for key in REQUIRED_KEYS if key not in plan]
    if missing:
        raise ValueError("plan に必須キーがありません: " + ", ".join(missing))

    # 設定から、資源の階層と層の並びを取り出す
    config = plan["config"]
    if not isinstance(config, dict):
        raise TypeError("config は辞書で指定してください")
    for key in ("tier", "layers"):
        if key not in config:
            raise ValueError("config に " + key + " がありません")
        if not isinstance(config[key], str):
            raise TypeError("config の " + key + " は文字列で指定してください")

    # 先頭の 2 行は、成否にかかわらず必ず出す
    lines = [
        "資源の階層: " + config["tier"],
        "層の並び: " + config["layers"],
    ]

    # ok の型と問題の一覧の型を確かめる
    if not isinstance(plan["ok"], bool):
        raise TypeError("ok は bool で指定してください")
    problems = plan["problems"]
    if not isinstance(problems, list):
        raise TypeError("problems は配列で指定してください")

    # 計画が成り立たない時は、問題を説明文にして並べる
    if not plan["ok"]:
        for problem in problems:
            if not isinstance(problem, str):
                raise TypeError("problems の要素は文字列で指定してください")
            try:
                # 符号なら、対応する説明文を使う
                lines.append(explain(problem))
            except ValueError:
                # 説明文が無い文は、元の文をそのまま示す
                lines.append("問題: " + problem)
        return lines

    # 計画が成り立つ時は、配置の層の数と歩数の見積もりを出す
    placement = plan["placement"]
    vram = _count_of(placement, "vram")
    ram = _count_of(placement, "ram")
    storage = _count_of(placement, "storage")
    lines.append("配置: VRAM " + str(vram) + " 層、RAM " + str(ram) + " 層、ストレージ " + str(storage) + " 層")

    # 歩数の見積もりは budget の steps を使う
    budget = plan["budget"]
    if not isinstance(budget, dict) or "steps" not in budget:
        raise ValueError("budget に steps がありません")
    lines.append("歩数の見積もり: " + str(budget["steps"]))
    return lines
