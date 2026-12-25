"""エージェント作業（Task）の状態と予算を管理する純粋な関数群です。

標準ライブラリのみを使い、実プロセス・ツール呼び出し・ファイル入出力は行いません。
すべての関数は入力の dict を変更せず、新しい dict を返します。
予算の値は数値のデータとして受け取り、実行には関与しません。
"""

# 有効な状態の一覧です。
STATES = ("created", "running", "paused", "done", "failed", "over_budget")

# 状態を表す dict のキーの一覧です。
REQUIRED_KEYS = ("name", "budget_steps", "used_steps", "state", "history")


# {"責務":"作業名が空でない文字列か検査する","処理":["str でない場合はエラーにする","空文字の場合はエラーにする"],"引数":{"name":"作業名"},"戻り値":"なし","エラー":"str でない、または空の場合に ValueError"}
def _check_name(name):
    # 作業名は空でない文字列だけを許可する
    if not isinstance(name, str):
        raise ValueError("name は文字列で指定してください。")
    if name == "":
        raise ValueError("name は空にできません。")


# {"責務":"整数の予算・コストを検査する","処理":["bool を除外する","int でない場合はエラーにする","0 未満の場合はエラーにする"],"引数":{"value":"検査する値","label":"エラー表示に使う項目名"},"戻り値":"なし","エラー":"bool・int 以外・負の値の場合に ValueError"}
def _check_int(value, label):
    # bool は int の部分型なので先に除外する
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(label + " は整数で指定してください。")
    if value < 0:
        raise ValueError(label + " は 0 以上で指定してください。")


# {"責務":"作業 dict の形と状態を検査する","処理":["dict でない場合はエラーにする","必須キーの欠落を検査する","状態が有効な値か検査する"],"引数":{"task":"検査する作業 dict"},"戻り値":"なし","エラー":"dict でない・キー欠落・未知の状態の場合に ValueError"}
def _check_task(task):
    # 作業 dict の型を確認する
    if not isinstance(task, dict):
        raise ValueError("task は dict で指定してください。")
    for key in REQUIRED_KEYS:
        if key not in task:
            raise ValueError("task に必要なキーがありません: " + key)
    if task["state"] not in STATES:
        raise ValueError("未知の状態です: " + str(task["state"]))


# {"責務":"状態遷移を1件記録した新しい作業 dict を作る","処理":["作業 dict をコピーする","履歴の末尾に (遷移元, 遷移先) を追加する","状態を遷移先に更新する"],"引数":{"task":"元の作業 dict","to_state":"遷移先の状態"},"戻り値":"新しい作業 dict","エラー":"なし"}
def _transit(task, to_state):
    # 元の dict と履歴リストを変更しないように新しく作る
    new = dict(task)
    new["history"] = list(task["history"]) + [(task["state"], to_state)]
    new["state"] = to_state
    return new


# {"責務":"予算つきの新しい作業 dict を作る","処理":["作業名と予算を検査する","使用量0・状態 created・空の履歴で dict を作る"],"引数":{"name":"作業名（空でない文字列）","budget_steps":"予算ステップ数（0 以上の整数）"},"戻り値":"作業 dict（state は created）","エラー":"引数の型・範囲が不正な場合に ValueError"}
def new_task(name, budget_steps):
    # 引数を検査してから初期状態の dict を返す
    _check_name(name)
    _check_int(budget_steps, "budget_steps")
    return {
        "name": name,
        "budget_steps": budget_steps,
        "used_steps": 0,
        "state": "created",
        "history": [],
    }


# {"責務":"作成済みの作業を実行中にする","処理":["作業 dict を検査する","状態が created か確認する","状態を running に遷移させる"],"引数":{"task":"作業 dict（state は created）"},"戻り値":"新しい作業 dict（state は running）","エラー":"dict でない場合、または状態が created でない場合に ValueError"}
def start(task):
    # created 以外からは開始できない
    _check_task(task)
    if task["state"] != "created":
        raise ValueError("開始できるのは created の作業だけです。現在の状態: " + task["state"])
    return _transit(task, "running")


# {"責務":"実行中の作業に1ステップ分のコストを加える","処理":["作業 dict とコストを検査する","状態が running か確認する","使用量に cost を加える","使用量が予算を超えたら over_budget、それ以外は running にする"],"引数":{"task":"作業 dict（state は running）","cost":"このステップのコスト（0 以上の整数）"},"戻り値":"新しい作業 dict（使用量と状態を更新）","エラー":"dict 不正・cost 不正・状態が running でない場合に ValueError"}
def step(task, cost):
    # 実行中以外では1ステップも進めない
    _check_task(task)
    _check_int(cost, "cost")
    if task["state"] != "running":
        raise ValueError("step は running の作業だけに使えます。現在の状態: " + task["state"])
    used = task["used_steps"] + cost
    # 予算ちょうどは到達として扱い、超えた時だけ停止する
    to_state = "over_budget" if used > task["budget_steps"] else "running"
    new = _transit(task, to_state)
    new["used_steps"] = used
    return new


# {"責務":"実行中の作業を一時停止する","処理":["作業 dict を検査する","状態が running か確認する","状態を paused に遷移させる"],"引数":{"task":"作業 dict（state は running）"},"戻り値":"新しい作業 dict（state は paused）","エラー":"dict でない場合、または状態が running でない場合に ValueError"}
def pause(task):
    # 停止できるのは実行中の作業だけ
    _check_task(task)
    if task["state"] != "running":
        raise ValueError("pause は running の作業だけに使えます。現在の状態: " + task["state"])
    return _transit(task, "paused")


# {"責務":"一時停止中の作業を再開する。予算超過の作業は超過のまま保つ","処理":["作業 dict を検査する","paused の時は running に遷移させる","over_budget の時は状態を変えず履歴に同じ状態の記録を残す","それ以外はエラーにする"],"引数":{"task":"作業 dict（state は paused または over_budget）"},"戻り値":"新しい作業 dict","エラー":"dict でない場合、または状態が paused・over_budget 以外の場合に ValueError"}
def resume(task):
    # 予算超過の作業は再開しても実行に戻さない
    _check_task(task)
    if task["state"] == "paused":
        return _transit(task, "running")
    if task["state"] == "over_budget":
        return _transit(task, "over_budget")
    raise ValueError("resume は paused の作業だけに使えます。現在の状態: " + task["state"])


# {"責務":"実行中または一時停止中の作業を終了させる","処理":["作業 dict と ok を検査する","状態が running または paused か確認する","ok が True なら done、False なら failed に遷移させる"],"引数":{"task":"作業 dict（state は running または paused）","ok":"成功なら True、失敗なら False（bool）"},"戻り値":"新しい作業 dict（state は done または failed）","エラー":"dict 不正・ok が bool でない・状態が running・paused 以外の場合に ValueError"}
def finish(task, ok):
    # 終了の結果は bool だけを受け付ける
    _check_task(task)
    if not isinstance(ok, bool):
        raise ValueError("ok は bool で指定してください。")
    if task["state"] not in ("running", "paused"):
        raise ValueError("finish は running または paused の作業だけに使えます。現在の状態: " + task["state"])
    return _transit(task, "done" if ok else "failed")
