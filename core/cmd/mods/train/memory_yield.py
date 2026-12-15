# 他の作業のために、学習や推論が使う VRAM を退避させる順番を決める純粋な判定（U3722）。実際の退避は呼び出し側が行う。
# {"責務":{"_check_size":"VRAM の量（MB）が 0 以上の int であることを確かめる"},
#  "処理":["bool でないか確かめる","int か確かめる","0 以上か確かめる"],
#  "引数":{"value":"確かめる量（MB）","label":"エラー文に出す項目名"},"戻り値":{"value":"確かめた量"},
#  "副作用":{"対象":"なし"},"エラー":{"ValueError":"int でない、bool、または負の値"}}
def _check_size(value, label):
    # bool は int の一種だが、量としては受け付けない
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{label} は int である必要があります")
    # 負の量は退避の計算を壊すので拒否する
    if value < 0:
        raise ValueError(f"{label} は 0 以上である必要があります")
    return value


# {"責務":{"_check_jobs":"作業の一覧の形・名前の重複・優先度・VRAM の量を確かめ、確かめた作業の一覧を返す"},
#  "処理":["一覧が list か tuple か確かめる","各要素が dict か確かめる","name が空でない str か確かめる",
#          "name の重複がないか確かめる","priority が bool でない int か確かめる","vram_mb を _check_size で確かめる"],
#  "引数":{"jobs":"作業の一覧（各要素は name・priority・vram_mb を持つ dict）"},
#  "戻り値":{"checked":"確かめた作業の dict の list"},
#  "副作用":{"対象":"なし"},
#  "エラー":{"ValueError":"一覧・要素の形が違う、name が空・重複、priority が int でない、vram_mb が不正"}}
def _check_jobs(jobs):
    # 作業の一覧は list か tuple でなければ順に読めない
    if not isinstance(jobs, (list, tuple)):
        raise ValueError("jobs は list である必要があります")
    checked = []
    seen_names = set()
    for job in jobs:
        # 各作業は dict で name・priority・vram_mb を持つ
        if not isinstance(job, dict):
            raise ValueError("各作業は dict である必要があります")
        name = job.get("name")
        # 名前は空でない文字列で、一覧の中で一意でなければならない
        if not isinstance(name, str) or name == "":
            raise ValueError("name は空でない str である必要があります")
        if name in seen_names:
            raise ValueError(f"name が重複しています: {name}")
        seen_names.add(name)
        priority = job.get("priority")
        # 優先度は bool でない int で、小さいほど先に退避される
        if isinstance(priority, bool) or not isinstance(priority, int):
            raise ValueError(f"priority は int である必要があります: {name}")
        vram_mb = _check_size(job.get("vram_mb"), f"vram_mb（{name}）")
        checked.append({"name": name, "priority": priority, "vram_mb": vram_mb})
    return checked


# {"責務":{"plan_yield":"必要な VRAM を空けるために、優先度の低い作業から順に退避させる名前の一覧を決める"},
#  "処理":["必要量・空き量・作業の一覧を確かめる","空き量だけで足りるなら空の一覧を返す",
#          "優先度の小さい順（同じ優先度は名前順）に並べる","VRAM を 0 MB 使う作業は退避しても効かないので飛ばす",
#          "空き量と退避量の合計が必要量以上になるまで名前を追加する","足りなければ ValueError にする"],
#  "引数":{"jobs":"作業の一覧（各要素は {\"name\": str, \"priority\": int, \"vram_mb\": int}）",
#          "need_vram_mb":"必要な VRAM の量（MB、0 以上の int）","free_vram_mb":"今の空き VRAM の量（MB、0 以上の int）"},
#  "戻り値":{"paused":"退避させる作業の名前の list（退避する順）"},
#  "副作用":{"対象":"なし（退避そのものは呼び出し側が行う）"},
#  "エラー":{"ValueError":"量・作業の形が不正、名前の重複、全ての作業を退避しても必要量に届かない"},
#  "補足":["優先度は小さいほど低い（先に退避される）", "空き量だけで足りる時は何も退避しない"]}
def plan_yield(jobs, need_vram_mb, free_vram_mb):
    _check_size(need_vram_mb, "need_vram_mb")
    _check_size(free_vram_mb, "free_vram_mb")
    checked = _check_jobs(jobs)
    # 空き量だけで足りるなら退避は不要
    if free_vram_mb >= need_vram_mb:
        return []
    # 優先度の小さい順に並べ、同じ優先度は名前順にして結果を毎回同じにする
    ordered = sorted(checked, key=lambda job: (job["priority"], job["name"]))
    paused = []
    freed = 0
    for job in ordered:
        # 必要量に届いたら、それ以上は退避しない
        if free_vram_mb + freed >= need_vram_mb:
            break
        # VRAM を使っていない作業は退避しても効かないので飛ばす
        if job["vram_mb"] == 0:
            continue
        paused.append(job["name"])
        freed += job["vram_mb"]
    # 全ての作業を退避しても足りない時は、呼び出し側に知らせる
    if free_vram_mb + freed < need_vram_mb:
        raise ValueError("全ての作業を退避しても必要な VRAM に届きません")
    return paused
