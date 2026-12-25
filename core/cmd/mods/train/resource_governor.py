# Host Resource Governor（Issue #51）の純粋な判定関数。標準ライブラリのみを使い、タスクを止めたり移したりしない。
# 資源の値（ホストの RAM/VRAM など）は引数の辞書として受け取り、この関数の中では OS や GPU を調べない。

# {"責務":"タスクの資源要求と予算から、実行するもの・待機するもの・退避するものを判定する。実際の停止や移動は行わない",
#  "処理":["タスクと予算の型と値を検査する","名前の重複を検査する","予算から予約を引いた使える量を求める","優先度の高い順（同じ優先度は名前順）に並べる","順に、残りに収まるものは実行、収まらないものは待機または退避にする"],
#  "引数":{"tasks":"タスクの list。各要素は name・priority（0-9）・vram_mb・ram_mb（0以上の整数）・running（bool）を持つ辞書","budget":"予算の辞書。vram_mb・ram_mb・reserve_vram_mb・reserve_ram_mb（0以上の整数）を持つ"},
#  "戻り値":"辞書 {run: 実行する名前の list, pause: 待機・退避する名前の list, reason: 名前から理由の文への辞書}",
#  "副作用":"なし。引数を書き換えず、ファイルや通信も行わない",
#  "エラー":"型や値が不正な時、名前が重複する時は ValueError（日本語のメッセージ）"}
def decide(tasks, budget):
    _check_budget(budget)
    checked = _check_tasks(tasks)
    usable_vram = max(0, budget["vram_mb"] - budget["reserve_vram_mb"])
    usable_ram = max(0, budget["ram_mb"] - budget["reserve_ram_mb"])
    # 優先度の高い順、同じ優先度は名前の昇順にする
    ordered = sorted(checked, key=lambda t: (-t["priority"], t["name"]))
    remain_vram = usable_vram
    remain_ram = usable_ram
    run = []
    pause = []
    reason = {}
    for task in ordered:
        name = task["name"]
        if task["vram_mb"] <= remain_vram and task["ram_mb"] <= remain_ram:
            # 残りに収まるものは順に予約して実行する
            remain_vram -= task["vram_mb"]
            remain_ram -= task["ram_mb"]
            run.append(name)
            reason[name] = "資源に収まるため実行"
        elif task["running"]:
            # 実行中で収まらないものは、止めずに退避の対象として扱う
            pause.append(name)
            reason[name] = "優先度が低く退避"
        else:
            pause.append(name)
            reason[name] = "資源が足りない"
    return {"run": run, "pause": pause, "reason": reason}


# {"責務":"予算の辞書の型と値を検査する",
#  "処理":["辞書かを確かめる","必要な四つの項目が整数（bool を除く）で 0 以上かを確かめる"],
#  "引数":{"budget":"検査する予算の値"},
#  "戻り値":"なし（問題がなければ何も返さない）",
#  "副作用":"なし",
#  "エラー":"辞書でない・項目が無い・整数でない・負の値の時は ValueError"}
def _check_budget(budget):
    if not isinstance(budget, dict):
        raise ValueError("budget は辞書で指定してください")
    for key in ("vram_mb", "ram_mb", "reserve_vram_mb", "reserve_ram_mb"):
        if key not in budget:
            raise ValueError("budget に " + key + " がありません")
        _check_int(budget[key], "budget の " + key)


# {"責務":"タスクの list の型と値を検査し、検査済みの辞書の list を返す",
#  "処理":["list かを確かめる","各要素が辞書かを確かめる","name・priority・vram_mb・ram_mb・running の型と範囲を確かめる","名前の重複を確かめる"],
#  "引数":{"tasks":"検査するタスクの値"},
#  "戻り値":"検査を通ったタスクの辞書の list",
#  "副作用":"なし",
#  "エラー":"型・範囲・名前の重複が不正な時は ValueError"}
def _check_tasks(tasks):
    if not isinstance(tasks, list):
        raise ValueError("tasks は list で指定してください")
    seen = set()
    checked = []
    for index, task in enumerate(tasks):
        if not isinstance(task, dict):
            raise ValueError("tasks の " + str(index) + " 番目は辞書で指定してください")
        for key in ("name", "priority", "vram_mb", "ram_mb", "running"):
            if key not in task:
                raise ValueError("tasks の " + str(index) + " 番目に " + key + " がありません")
        name = task["name"]
        if not isinstance(name, str) or name == "":
            raise ValueError("name は空でない文字列で指定してください")
        if name in seen:
            raise ValueError("タスク名が重複しています: " + name)
        seen.add(name)
        priority = task["priority"]
        _check_int(priority, name + " の priority")
        if not 0 <= priority <= 9:
            raise ValueError(name + " の priority は 0 から 9 の整数で指定してください")
        _check_int(task["vram_mb"], name + " の vram_mb")
        _check_int(task["ram_mb"], name + " の ram_mb")
        if not isinstance(task["running"], bool):
            raise ValueError(name + " の running は bool で指定してください")
        checked.append(dict(task))
    return checked


# {"責務":"値が整数（bool を除く）で 0 以上かを検査する",
#  "処理":["bool を除いた int かを確かめる","0 以上かを確かめる"],
#  "引数":{"value":"検査する値","label":"エラー文に出す項目の名前"},
#  "戻り値":"なし",
#  "副作用":"なし",
#  "エラー":"整数でない・負の時は ValueError"}
def _check_int(value, label):
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(label + " は整数で指定してください")
    if value < 0:
        raise ValueError(label + " は 0 以上で指定してください")
