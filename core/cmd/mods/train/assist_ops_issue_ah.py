"""作業状態（agent_task_state）の操作をイベント列で適用する補助操作です。

実プロセスや外部ツールは起動せず、純粋な状態遷移だけを行います。
"""

from agent_task_state import finish, pause, resume, start, step


# {"責務":"必須キーが params にあるか検査する","処理":["キーごとに存在を確認する","欠落があれば日本語のエラーにする"],"引数":{"params":"検査する dict","keys":"必須キーの一覧"},"戻り値":"なし","エラー":"キーが欠落している場合に ValueError"}
def _require_keys(params, keys):
    # 欠落したキーを1つずつ確認する
    for key in keys:
        if key not in params:
            raise ValueError("必須キーがありません: " + key)


# {"責務":"1件のイベントを作業 dict に適用する","処理":["イベントが dict か検査する","op に応じて状態関数を呼ぶ","未知の op はエラーにする"],"引数":{"task":"現在の作業 dict","event":"イベント dict（op と必要な値を含む）"},"戻り値":"新しい作業 dict","エラー":"イベント不正・未知の op・状態遷移の不正の場合に ValueError"}
def _apply_event(task, event):
    # イベントの形を先に確認する
    if not isinstance(event, dict):
        raise ValueError("events の要素は dict で指定してください。")
    if "op" not in event:
        raise ValueError("イベントに op がありません。")
    op = event["op"]
    if op == "start":
        return start(task)
    if op == "step":
        _require_keys(event, ("cost",))
        return step(task, event["cost"])
    if op == "pause":
        return pause(task)
    if op == "resume":
        return resume(task)
    if op == "finish":
        _require_keys(event, ("ok",))
        return finish(task, event["ok"])
    raise ValueError("未知の op です: " + str(op))


# {"責務":"作業 dict にイベント列を順に適用し、最終状態を返す","処理":["params が dict か検査する","task と events の存在を確認する","created の作業は先に開始する","events を先頭から順に適用する"],"引数":{"params":"{\"task\": 作業 dict, \"events\": イベント dict のリスト}"},"戻り値":"{\"task\": 最終の作業 dict}","エラー":"params が dict でない場合は TypeError、キー欠落や不正なイベントの場合は ValueError"}
def run_task_apply(params):
    # 引数の型を確認し、dict でなければ TypeError にする
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください。")
    _require_keys(params, ("task", "events"))
    events = params["events"]
    if not isinstance(events, list):
        raise ValueError("events は list で指定してください。")
    task = params["task"]
    # 作成直後の作業は、最初のイベントの前に開始しておく
    if isinstance(task, dict) and task.get("state") == "created":
        task = start(task)
    for event in events:
        task = _apply_event(task, event)
    return {"task": task}


# 補助操作の名前と処理関数の対応表です。
OPS = {"utility_task_apply": run_task_apply}
