# 注釈の配置（U2803）。印の位置から、注釈の文字の枠が重ならない位置を決める。
# 描画と画像の読み込みは行わない。標準ライブラリだけを使う。
import math

# 既に置いた枠と重なる時に下へずらす回数の上限（超えたら配置しない）
MAX_SHIFTS = 100


# {"責務":{"_check_size":"画面の幅・高さが正の有限の数かを検査する"},
#  "処理":["bool を拒否する","int と float 以外を拒否する","inf と nan を拒否する","0 以下を拒否する"],
#  "引数":{"value":"検査する値","name":"エラー文に出す項目名"},
#  "戻り値":"なし（問題があれば例外）",
#  "エラー":{"ValueError":"数でない・bool・有限でない・正でない場合"}}
def _check_size(value, name):
    # bool は int の一種だが、大きさとしては意味がないので拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数で指定してください")
    if not math.isfinite(value):
        raise ValueError(f"{name} は有限の数で指定してください")
    if value <= 0:
        raise ValueError(f"{name} は正の数で指定してください")


# {"責務":{"_check_coord":"印の位置や枠の値が有限の数かを検査する"},
#  "処理":["bool を拒否する","int と float 以外を拒否する","inf と nan を拒否する"],
#  "引数":{"value":"検査する値","name":"エラー文に出す項目名"},
#  "戻り値":"なし（問題があれば例外）",
#  "エラー":{"ValueError":"数でない・bool・有限でない場合"}}
def _check_coord(value, name):
    # 符号と大きさは呼び出し側の条件で決まるので、ここでは有限の数だけを見る
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数で指定してください")
    if not math.isfinite(value):
        raise ValueError(f"{name} は有限の数で指定してください")


# {"責務":{"_check_annotation":"注釈 1 件の形と値を検査する"},
#  "処理":["dict であることを確かめる","id が空でない文字列かを確かめる","x・y が有限の数かを確かめる","w・h が有限の正の数かを確かめる"],
#  "引数":{"ann":"検査する注釈の dict"},
#  "戻り値":"なし（問題があれば例外）",
#  "エラー":{"ValueError":"dict でない・id が空・数の条件を満たさない場合"}}
def _check_annotation(ann):
    if not isinstance(ann, dict):
        raise ValueError("注釈は dict で指定してください")
    ann_id = ann.get("id")
    if not isinstance(ann_id, str) or ann_id == "":
        raise ValueError("注釈の id は空でない文字列で指定してください")
    _check_coord(ann.get("x"), "x")
    _check_coord(ann.get("y"), "y")
    _check_size(ann.get("w"), "w")
    _check_size(ann.get("h"), "h")


# {"責務":{"_clamp":"枠を画面の内側へ寄せる"},
#  "処理":["右端・下端を超えたら、枠が収まる位置へ寄せる","負になったら 0 にする"],
#  "引数":{"pos":"枠の左端または上端","size":"枠の幅または高さ","limit":"画面の幅または高さ"},
#  "戻り値":"寄せた後の位置",
#  "エラー":{}}
def _clamp(pos, size, limit):
    # 右端（下端）が画面を超えるなら、画面の内側に収まる位置へ戻す
    if pos + size > limit:
        pos = limit - size
    # それでも負になる（枠が画面より大きい）なら 0 にする
    if pos < 0:
        pos = 0
    return pos


# {"責務":{"_overlaps":"二つの枠が面積をもって重なるかを判定する"},
#  "処理":["x 方向に重なるかを見る","y 方向に重なるかを見る","両方重なる時だけ真を返す（辺が接するだけは重ならない）"],
#  "引数":{"a":"枠 (x, y, w, h) の tuple","b":"枠 (x, y, w, h) の tuple"},
#  "戻り値":"重なれば True、そうでなければ False",
#  "エラー":{}}
def _overlaps(a, b):
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    # 辺が接するだけの場合は重なりとしない（厳密な不等号で判定する）
    return ax < bx + bw and bx < ax + aw and ay < by + bh and by < ay + ah


# {"責務":{"layout_annotations":"注釈の枠の位置を決める（重なりを避け、画面の内側に置く）"},
#  "処理":["幅・高さと注釈の列を検査する","id の重複を拒否する","入力の順に、印の右下に枠を置き画面の内側へ寄せる","既に置いた枠と重なれば、高さ分ずつ下へずらす（最大 MAX_SHIFTS 回）","上限を超えたら placed を False にし、座標は印の位置のままにする"],
#  "引数":{"width":"画面の幅（正の有限の数）","height":"画面の高さ（正の有限の数）","annotations":"注釈の列 {id, x, y, w, h}"},
#  "戻り値":"注釈の列 {id, x, y, placed}（入力の順）",
#  "副作用":{"ファイル":"なし","ネットワーク":"なし"},
#  "エラー":{"ValueError":"幅・高さが正でない、id が空・重複、数値が NaN・無限大、bool を数として渡した場合"}}
def layout_annotations(width, height, annotations):
    _check_size(width, "width")
    _check_size(height, "height")
    if not isinstance(annotations, (list, tuple)):
        raise ValueError("annotations は list で指定してください")

    # 先に全件を検査し、途中で配置を始めてから失敗しないようにする
    seen_ids = set()
    for ann in annotations:
        _check_annotation(ann)
        if ann["id"] in seen_ids:
            raise ValueError(f"注釈の id が重複しています: {ann['id']}")
        seen_ids.add(ann["id"])

    # 配置済みの枠（重なり判定に使う）
    placed_boxes = []
    results = []
    for ann in annotations:
        ann_id = ann["id"]
        mark_x = float(ann["x"])
        mark_y = float(ann["y"])
        w = float(ann["w"])
        h = float(ann["h"])

        # 印の右下に枠の左上を置き、画面の内側へ寄せる
        x = _clamp(mark_x, w, width)
        y = _clamp(mark_y, h, height)

        # 重なる間は高さ分ずつ下へずらす（上限を超えたら配置しない）
        shifts = 0
        while any(_overlaps((x, y, w, h), b) for b in placed_boxes):
            if shifts >= MAX_SHIFTS:
                break
            shifts += 1
            y = _clamp(y + h, h, height)

        # 上限内に重なりを解消できたかを判定する
        still_overlapping = any(_overlaps((x, y, w, h), b) for b in placed_boxes)
        if still_overlapping:
            # 配置できなかった注釈は、枠を置かず元の印の位置のまま返す
            results.append({"id": ann_id, "x": mark_x, "y": mark_y, "placed": False})
            continue

        placed_boxes.append((x, y, w, h))
        results.append({"id": ann_id, "x": x, "y": y, "placed": True})
    return results
