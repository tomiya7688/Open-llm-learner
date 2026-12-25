# Issue #155 の能力別容量再利用計画。容量ユニットを能力ごとに「保持・再利用・廃棄」へ振り分ける純粋関数をまとめる（標準ライブラリのみ）。
# 重みの再利用や再学習は行わず、ユニットの id の振り分けだけを決める。

from collections import Counter
from typing import Any


# {"責務":"容量ユニットの一覧を検証する","処理":["units が list か確かめる","各要素が dict か確かめる","id と ability が str か確かめる","used が 0 以上の int（bool を除く）か確かめる","id の重複を検出する"],"引数":{"units":"容量ユニットの list"},"戻り値":"なし","エラー":"型や値が不正な時は ValueError を送出する"}
def _validate_units(units: Any) -> None:
    # 一覧が list でない時は、以降の走査ができないので直ちに止める
    if not isinstance(units, list):
        raise ValueError("units は list で指定してください。")
    seen: set = set()
    for index, unit in enumerate(units):
        if not isinstance(unit, dict):
            raise ValueError(f"units[{index}] は dict で指定してください。")
        uid = unit.get("id")
        ability = unit.get("ability")
        used = unit.get("used")
        if not isinstance(uid, str):
            raise ValueError(f"units[{index}] の id は str で指定してください。")
        if not isinstance(ability, str):
            raise ValueError(f"units[{index}] の ability は str で指定してください。")
        # bool は int の派生なので、真偽値を個数として通さないために除く
        if isinstance(used, bool) or not isinstance(used, int) or used < 0:
            raise ValueError(f"units[{index}] の used は 0 以上の int で指定してください。")
        if uid in seen:
            raise ValueError(f"units の id が重複しています: {uid}")
        seen.add(uid)


# {"責務":"能力ごとの必要数を検証する","処理":["need が dict か確かめる","キーが str か確かめる","値が 0 以上の int（bool を除く）か確かめる"],"引数":{"need":"能力名から必要数への dict"},"戻り値":"なし","エラー":"型や値が不正な時は ValueError を送出する"}
def _validate_need(need: Any) -> None:
    if not isinstance(need, dict):
        raise ValueError("need は dict で指定してください。")
    for ability, count in need.items():
        if not isinstance(ability, str):
            raise ValueError("need のキーは str で指定してください。")
        if isinstance(count, bool) or not isinstance(count, int) or count < 0:
            raise ValueError(f"need[{ability}] は 0 以上の int で指定してください。")


# {"責務":"保持する最小数を検証する","処理":["keep_min が int（bool を除く）か確かめる","0 以上か確かめる"],"引数":{"keep_min":"能力ごとに保持する最小数"},"戻り値":"なし","エラー":"型や値が不正な時は ValueError を送出する"}
def _validate_keep_min(keep_min: Any) -> None:
    if isinstance(keep_min, bool) or not isinstance(keep_min, int) or keep_min < 0:
        raise ValueError("keep_min は 0 以上の int で指定してください。")


# {"責務":"ユニットの使用回数を id で引けるようにする","処理":["units を走査し、id から used への dict を作る"],"引数":{"units":"検証済みの容量ユニットの list"},"戻り値":"id から used への dict","エラー":"なし（検証は呼び出し側で済ませる）"}
def _used_by_id(units: list) -> dict:
    return {unit["id"]: unit["used"] for unit in units}


# {"責務":"ユニットの id を決まった順（使用回数の多い順、同数は id の昇順）に並べる","処理":["使用回数の降順、同数なら id の昇順の鍵で並べる"],"引数":{"ids":"並べる id の list","used_of":"id から used への dict"},"戻り値":"並べ替えた id の list","エラー":"なし"}
def _sorted_ids(ids: list, used_of: dict) -> list:
    return sorted(ids, key=lambda uid: (-used_of[uid], uid))


# {"責務":"容量ユニットを能力ごとに保持・再利用・廃棄へ振り分ける計画を作る","処理":["units・need・keep_min を検証する","能力ごとにユニットをまとめる","能力名の昇順に、使用回数の多い順（同数は id）で並べる","上位 keep_min 件を keep に入れる","残りのうち、能力の件数が need を超える分だけ reuse に入れる","それ以外の残りを retire に入れる","各リストを（-used, id）の順に整える"],"引数":{"units":"容量ユニットの list（id・ability・used）","need":"能力名から必要数への dict（無い能力は 0 とみなす）","keep_min":"能力ごとに保持する最小数（既定 1）"},"戻り値":"{\"keep\": [id], \"reuse\": [id], \"retire\": [id]} の dict","エラー":"入力の型や値が不正な時は ValueError を送出する"}
def plan_reuse(units: list, need: dict, keep_min: int = 1) -> dict:
    _validate_units(units)
    _validate_need(need)
    _validate_keep_min(keep_min)

    # 能力ごとに束ねる。能力名の昇順に処理して、結果を決まった順にする
    groups: dict = {}
    for unit in units:
        groups.setdefault(unit["ability"], []).append(unit)
    used_of = _used_by_id(units)

    keep: list = []
    reuse: list = []
    retire: list = []
    for ability in sorted(groups):
        ordered = _sorted_ids([u["id"] for u in groups[ability]], used_of)
        kept = ordered[:keep_min]
        rest = ordered[keep_min:]
        # 必要数を超えた件数だけ再利用の候補にする。need に無い能力は必要数 0 とみなす
        excess = max(0, len(ordered) - need.get(ability, 0))
        moved = min(excess, len(rest))
        keep.extend(kept)
        reuse.extend(rest[:moved])
        retire.extend(rest[moved:])

    return {
        "keep": _sorted_ids(keep, used_of),
        "reuse": _sorted_ids(reuse, used_of),
        "retire": _sorted_ids(retire, used_of),
    }


# {"責務":"計画の再利用ユニットを、不足している能力へ割り当てた後にまだ足りない数を能力ごとに返す","処理":["plan・need・units を検証する","plan の id が units にあるか確かめる","保持ユニットを能力ごとに数える","不足数の多い能力を能力名の昇順に並べる","再利用ユニットを順に、不足している能力へ割り当てる（同じ能力のユニットは割り当てない）","need から保持数と割り当て数を引き、0 未満は 0 にする"],"引数":{"plan":"plan_reuse の戻り値の dict","need":"能力名から必要数への dict","units":"容量ユニットの list"},"戻り値":"能力名から、まだ足りない数への dict（need のキーすべて）","副作用":"なし（引数の plan・need・units は変更しない）","エラー":"入力の型や値が不正な時、または plan の id が units に無い時は ValueError を送出する"}
def reuse_targets(plan: dict, need: dict, units: list) -> dict:
    _validate_units(units)
    _validate_need(need)
    if not isinstance(plan, dict):
        raise ValueError("plan は dict で指定してください。")
    for key in ("keep", "reuse", "retire"):
        if key not in plan or not isinstance(plan[key], list):
            raise ValueError(f"plan[{key}] は list で指定してください。")

    ability_of = {u["id"]: u["ability"] for u in units}
    for key in ("keep", "reuse", "retire"):
        for uid in plan[key]:
            if uid not in ability_of:
                raise ValueError(f"plan の id が units にありません: {uid}")

    # 保持ユニットが能力ごとに何件あるかを数える
    kept_count = Counter(ability_of[uid] for uid in plan["keep"])
    # 再利用ユニットは、使用回数の多い順（plan の並び順）に割り当てる
    pool = list(plan["reuse"])
    assigned: Counter = Counter()

    # 能力名の昇順に、不足している能力へ再利用ユニットを割り当てる
    for ability in sorted(need):
        short = need[ability] - kept_count.get(ability, 0)
        index = 0
        while short > 0 and index < len(pool):
            # 同じ能力のユニットは、その能力へ戻さない（別の能力へ移す）
            if ability_of[pool[index]] == ability:
                index += 1
                continue
            pool.pop(index)
            assigned[ability] += 1
            short -= 1

    return {
        ability: max(0, need[ability] - kept_count.get(ability, 0) - assigned.get(ability, 0))
        for ability in sorted(need)
    }


# {"責務":"容量ユニットの使用量の合計を返す","処理":["units を検証する","各ユニットの used を合計する"],"引数":{"units":"容量ユニットの list（id・ability・used）"},"戻り値":"used の合計（int）","副作用":"なし","エラー":"入力の型や値が不正な時は ValueError を送出する"}
def capacity_total(units: list) -> int:
    _validate_units(units)
    return sum(unit["used"] for unit in units)
