"""Issue #170: 資源制約下の構成探索のためのパレート解と予算内の最良解を求める純粋関数群。

標準ライブラリのみを使う。点は数値キーを持つ dict とし、目的関数は (キー, "max" または "min") の組のリストで指定する。
外部への入出力や副作用はない。
"""

# 目的関数の方向として許可する値。
_VALID_DIRECTIONS = ("max", "min")


# {"責務":"目的関数の指定を検証する","処理":["リストまたはタプルで1つ以上あるか確認する","各要素が (キー, 方向) の2要素か確認する","方向が max か min か確認する"],"引数":{"objectives":"(キー, 方向) の組のリスト"},"戻り値":"なし（不正時は例外）","エラー":"ValueError: 形式や方向が不正な時"}
def _validate_objectives(objectives):
    # 目的関数が空だと比較の基準が無くなるため、1つ以上を必須にする。
    if not isinstance(objectives, (list, tuple)) or len(objectives) == 0:
        raise ValueError("目的関数はキーと方向の組のリストで、1つ以上必要です")
    for item in objectives:
        if not isinstance(item, (list, tuple)) or len(item) != 2:
            raise ValueError("目的関数の各要素は (キー, 方向) の2要素で指定してください")
        _, direction = item
        if direction not in _VALID_DIRECTIONS:
            raise ValueError("方向は max か min で指定してください: " + repr(direction))


# {"責務":"値が数値であることを確認する","処理":["bool を除く int と float か判定する","数値でなければ説明付きの例外を投げる"],"引数":{"value":"検査する値","name":"エラー表示に使う名前"},"戻り値":"なし（不正時は例外）","エラー":"ValueError: 数値でない時"}
def _require_number(value, name):
    # bool は int の一種だが、比較の対象としては数値として扱わない。
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + " は数値で指定してください")


# {"責務":"点から指定キーの数値を取り出す","処理":["点が dict か確認する","キーが無ければ例外を投げる","値が数値か確認して返す"],"引数":{"point":"点を表す dict","key":"取り出すキー"},"戻り値":"キーに対応する数値","エラー":"TypeError: 点が dict でない時 / ValueError: キーが無い、または数値でない時"}
def _get_value(point, key):
    if not isinstance(point, dict):
        raise TypeError("点は dict で指定してください")
    if key not in point:
        raise ValueError("点に必要なキーがありません: " + repr(key))
    value = point[key]
    _require_number(value, "キー " + repr(key))
    return value


# {"責務":"点の列が列であることを確認する","処理":["list か tuple か判定する"],"引数":{"points":"点の列"},"戻り値":"なし（不正時は例外）","エラー":"TypeError: list か tuple でない時"}
def _require_points(points):
    if not isinstance(points, (list, tuple)):
        raise TypeError("points は list か tuple で指定してください")


# {"責務":"予算の上限指定を検証する","処理":["dict か確認する","各上限が数値か確認する"],"引数":{"limits":"キーから上限値への dict"},"戻り値":"なし（不正時は例外）","エラー":"TypeError: dict でない時 / ValueError: 上限が数値でない時"}
def _validate_limits(limits):
    if not isinstance(limits, dict):
        raise TypeError("limits は dict で指定してください")
    for key, limit in limits.items():
        _require_number(limit, "上限 " + repr(key))


# {"責務":"2点の間で一方が他方を支配するかを判定する","処理":["目的関数を検証する","全目的関数で両点の値を取り出す","全目的関数で a が b 以上（方向を考慮）か確かめる","1つ以上で厳密に良ければ True を返す"],"引数":{"a":"比較する点（支配する側の候補）","b":"比較される点","objectives":"(キー, 方向) の組のリスト"},"戻り値":"a が b を支配すれば True、そうでなければ False","エラー":"ValueError: 目的関数や値が不正な時 / TypeError: 点が dict でない時"}
def dominates(a, b, objectives):
    _validate_objectives(objectives)
    # 先に全キーを取り出し、途中で打ち切っても不足キーを見逃さないようにする。
    pairs = []
    for key, direction in objectives:
        pairs.append((_get_value(a, key), _get_value(b, key), direction))
    strictly_better = False
    for av, bv, direction in pairs:
        if direction == "max":
            # 最大化では a の値が小さい項目が1つでもあれば支配できない。
            if av < bv:
                return False
            if av > bv:
                strictly_better = True
        else:
            # 最小化では a の値が大きい項目が1つでもあれば支配できない。
            if av > bv:
                return False
            if av < bv:
                strictly_better = True
    return strictly_better


# {"責務":"点の列からパレート解（非支配解）を抽出する","処理":["目的関数と全点の値を検証する","各点について他のどの点にも支配されないか調べる","支配されない点を入力の順序のまま返す"],"引数":{"points":"点の list か tuple","objectives":"(キー, 方向) の組のリスト"},"戻り値":"パレート解の list（入力と同じ順序、空入力は空 list）","エラー":"ValueError: 目的関数や値が不正な時 / TypeError: points が列でない、または点が dict でない時"}
def pareto_front(points, objectives):
    _validate_objectives(objectives)
    _require_points(points)
    # 支配判定の前に全点の全キーを確認し、不足を早く見つけられるようにする。
    for point in points:
        for key, _ in objectives:
            _get_value(point, key)
    front = []
    for i, candidate in enumerate(points):
        dominated = False
        for j, other in enumerate(points):
            if i != j and dominates(other, candidate, objectives):
                dominated = True
                break
        if not dominated:
            front.append(candidate)
    return front


# {"責務":"上限を超えない点だけを残す","処理":["上限指定を検証する","各点について全上限キーの値が上限以下か調べる","全て満たす点を入力の順序のまま返す"],"引数":{"points":"点の list か tuple","limits":"キーから上限値への dict（値は以下判定）"},"戻り値":"予算内の点の list","エラー":"ValueError: 必要なキーが無い、または数値でない時 / TypeError: 型が不正な時"}
def within_budget(points, limits):
    _validate_limits(limits)
    _require_points(points)
    result = []
    for point in points:
        ok = True
        # 全キーを必ず確認し、途中で止めないことで不足キーを見逃さない。
        for key, limit in limits.items():
            if _get_value(point, key) > limit:
                ok = False
        if ok:
            result.append(point)
    return result


# {"責務":"予算内の点の中から目的値が最良の点を1つ選ぶ","処理":["方向を検証する","予算内の点を求める","最良の点を先頭から比べて更新する（同値は先に出た点を残す）"],"引数":{"points":"点の list か tuple","limits":"キーから上限値への dict","objective_key":"評価に使うキー","direction":"max か min"},"戻り値":"最良の点（dict）、予算内に点が無ければ None","エラー":"ValueError: 方向・キー・数値が不正な時 / TypeError: 型が不正な時"}
def best_under_budget(points, limits, objective_key, direction):
    if direction not in _VALID_DIRECTIONS:
        raise ValueError("方向は max か min で指定してください: " + repr(direction))
    candidates = within_budget(points, limits)
    best = None
    best_value = None
    for point in candidates:
        value = _get_value(point, objective_key)
        # 同値では更新せず、先に現れた点を残す。
        if best is None:
            best, best_value = point, value
        elif direction == "max" and value > best_value:
            best, best_value = point, value
        elif direction == "min" and value < best_value:
            best, best_value = point, value
    return best
