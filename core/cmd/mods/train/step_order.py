#!/usr/bin/env python3
# 作業の工程の順序を決める純粋な関数。外部への通信はしない。
# {"責務":{"step_order":"作業と前後の関係から、関係を満たす作業の順番を決める"},
#  "処理":["作業名と前後の関係の入力を検査する","トポロジカル順序を Kahn 法で求める","同じ順位の作業は入力の並びを優先する"],
#  "引数":{"steps":"作業名の一覧","before_after":"(先の作業, 後の作業) の組の一覧"},
#  "戻り値":{"order":"関係を満たす作業名の一覧"},"副作用":{},"エラー":{"ValueError":"入力が不正、または循環がある"}}

import heapq


def order_steps(steps, before_after):
    # {"責務":{"order_steps":"前後の関係を満たす作業の順番を返す"},"引数":{"steps":"作業名の一覧","before_after":"前後の関係の一覧"},"戻り値":{"order":"作業名の順番"},"副作用":{},"エラー":{"ValueError":"不正な入力または循環"}}
    # 作業名の一覧の検査（空でない文字列・重複なし）
    if not isinstance(steps, list):
        raise ValueError("steps は一覧である必要があります")
    seen = set()
    for name in steps:
        if not isinstance(name, str) or name == "":
            raise ValueError("作業名は空でない文字列である必要があります")
        if name in seen:
            raise ValueError("作業名が重複しています: " + name)
        seen.add(name)
    # 作業名から入力上の位置への対応（同じ順位のときに入力の並びを優先する）
    position = {name: index for index, name in enumerate(steps)}
    # 後続の作業の一覧と、先行する作業の数
    successors = {name: [] for name in steps}
    indegree = {name: 0 for name in steps}
    # 前後の関係の検査と、グラフの組み立て
    if not isinstance(before_after, list):
        raise ValueError("before_after は一覧である必要があります")
    for pair in before_after:
        if not isinstance(pair, (tuple, list)) or len(pair) != 2:
            raise ValueError("前後の関係は (先, 後) の2要素である必要があります")
        first, second = pair
        if first not in position or second not in position:
            raise ValueError("前後の関係に作業一覧にない作業名があります")
        if first == second:
            raise ValueError("作業が自分自身より前になることはできません: " + first)
        successors[first].append(second)
        indegree[second] += 1
    # 先行する作業が無いものを、入力の並び順で取り出す
    ready = [position[name] for name in steps if indegree[name] == 0]
    heapq.heapify(ready)
    order = []
    while ready:
        # 最も入力の早い作業を取り出して順番に加える
        name = steps[heapq.heappop(ready)]
        order.append(name)
        # その作業が先行していた後続の、先行数を減らす
        for nxt in successors[name]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                heapq.heappush(ready, position[nxt])
    # 全ての作業が並ばなければ循環がある
    if len(order) != len(steps):
        raise ValueError("前後の関係に循環があります")
    return order
