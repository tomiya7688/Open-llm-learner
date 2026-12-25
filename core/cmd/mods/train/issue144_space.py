"""Issue #144: 混合アーキテクチャ空間の構造探索を支える純粋関数群。

標準ライブラリのみを使い、副作用を持たない。
ブロックは {"kind": str, "width": int} の辞書で表す。
"""

import itertools

# 許可されるブロック種別。ここにない種別は拒否する。
ALLOWED_KINDS = ("attention", "ssm", "conv", "mlp", "recurrent")


# {"責務":"ブロック辞書の種別と幅を検証する","処理":["kind が許可種別か確認する","width が bool を除く1以上の int か確認する","検証済みのブロックを新しい辞書として返す"],"引数":{"block":"検証対象のブロック辞書"},"戻り値":"検証済みの新しいブロック辞書","エラー":"種別や幅が不正な場合は ValueError を送出する"}
def validate_block(block):
    # 辞書でない入力は種別・幅を取り出せないため、まず型を確かめる
    if not isinstance(block, dict):
        raise ValueError("ブロックは辞書である必要があります")
    kind = block.get("kind")
    width = block.get("width")
    # 種別は許可リストの文字列だけを受け付ける
    if kind not in ALLOWED_KINDS:
        raise ValueError(f"許可されていないブロック種別です: {kind!r}")
    # bool は int の部分型なので、幅の判定から明示的に除外する
    if isinstance(width, bool) or not isinstance(width, int) or width < 1:
        raise ValueError(f"幅は1以上の整数である必要があります: {width!r}")
    return {"kind": kind, "width": width}


# {"責務":"種別と幅の候補から構造の総数を数える","処理":["kinds と widths が空でないか確認する","各種別と各幅を検証する","depth が1以上の int か確認する","(種別数 × 幅数) の depth 乗を返す"],"引数":{"kinds":"ブロック種別のリスト","depth":"ブロック数（1以上の整数）","widths":"幅の候補のリスト"},"戻り値":"相異なるアーキテクチャの総数","エラー":"入力が不正な場合は ValueError を送出する"}
def count_space(kinds, depth, widths):
    # 候補リストは空だと総数が0になり探索の意味がないため拒否する
    _check_candidates(kinds, widths)
    _check_depth(depth)
    # 各ブロックは種別と幅の組を1つ選ぶので、組の数を depth 乗する（順序を区別）
    return (len(kinds) * len(widths)) ** depth


# {"責務":"種別と幅の候補から構造を辞書順に列挙する","処理":["候補と depth と limit を検証する","各ブロックの (種別, 幅) の直積を itertools.product で作る","種別を外側のループにして辞書順に並べる","先頭から limit 件だけ取り出して返す"],"引数":{"kinds":"ブロック種別のリスト","depth":"ブロック数（1以上の整数）","widths":"幅の候補のリスト","limit":"返す最大件数（1以上の整数）"},"戻り値":"アーキテクチャ（ブロック辞書のリスト）のリスト","エラー":"入力が不正な場合は ValueError を送出する"}
def enumerate_architectures(kinds, depth, widths, limit):
    # 候補と深さを検証してから列挙を始める
    _check_candidates(kinds, widths)
    _check_depth(depth)
    # limit は件数の上限なので、整数かつ1以上であることを確かめる
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ValueError(f"limit は1以上の整数である必要があります: {limit!r}")
    # 1ブロックの選択肢は (種別, 幅) の組。種別を先に並べ、直積の先頭要素を外側にする
    choices = list(itertools.product(kinds, widths))
    result = []
    # 直積を depth 回繰り返し、辞書順のアーキテクチャを先頭から集める
    for combo in itertools.product(choices, repeat=depth):
        if len(result) >= limit:
            break
        result.append([{"kind": kind, "width": width} for kind, width in combo])
    return result


# {"責務":"アーキテクチャ内の種別ごとのブロック数を数える","処理":["空でないか確認する","各ブロックを validate_block で検証する","種別ごとに件数を加算する"],"引数":{"architecture":"ブロック辞書のリスト"},"戻り値":"種別名をキー、ブロック数を値とする辞書","エラー":"空のアーキテクチャやブロックが不正な場合は ValueError を送出する"}
def mix_ratio(architecture):
    # 空の構造には混合比を定義できないため拒否する
    if not architecture:
        raise ValueError("アーキテクチャが空です")
    counts = {}
    # 各ブロックを検証してから、種別ごとの件数を加算する
    for block in architecture:
        checked = validate_block(block)
        kind = checked["kind"]
        counts[kind] = counts.get(kind, 0) + 1
    return counts


# {"責務":"種別と幅の候補リストを検証する","処理":["kinds と widths が空でない list か確認する","各種別が許可種別か確認する","各幅が bool を除く1以上の int か確認する"],"引数":{"kinds":"ブロック種別のリスト","widths":"幅の候補のリスト"},"戻り値":"なし","エラー":"候補が不正な場合は ValueError を送出する"}
def _check_candidates(kinds, widths):
    # 候補は list で、かつ空でないことを求める
    if not isinstance(kinds, list) or not kinds:
        raise ValueError("kinds は空でない list である必要があります")
    if not isinstance(widths, list) or not widths:
        raise ValueError("widths は空でない list である必要があります")
    # 種別は許可リストに含まれるものだけを使う
    for kind in kinds:
        if kind not in ALLOWED_KINDS:
            raise ValueError(f"許可されていないブロック種別です: {kind!r}")
    # 幅は validate_block と同じ基準で検証する
    for width in widths:
        if isinstance(width, bool) or not isinstance(width, int) or width < 1:
            raise ValueError(f"幅は1以上の整数である必要があります: {width!r}")


# {"責務":"ブロック数（depth）が1以上の整数か検証する","処理":["bool を除く int かを確認する","1以上かを確認する"],"引数":{"depth":"ブロック数"},"戻り値":"なし","エラー":"depth が不正な場合は ValueError を送出する"}
def _check_depth(depth):
    # bool は int として扱われるが、深さとしては意味を持たないので拒否する
    if isinstance(depth, bool) or not isinstance(depth, int) or depth < 1:
        raise ValueError(f"depth は1以上の整数である必要があります: {depth!r}")
