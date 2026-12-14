# 文字列の図の定義から SVG 文字列を作る（U2204）。フローチャートと、寸法（mm）の矩形の配置図（間取り図・型紙）を扱う。標準ライブラリだけを使う。
# {"責務":{"diagram_tools":"節・矢印・寸法の一覧から図の SVG 文字列を作る純粋な関数を提供する"},
#  "処理":["入力を検査する（空・重複 id・存在しない矢印の端・非有限の寸法を拒否）","フローチャートは節を縦に並べ、矢印を直線または右側の迂回路で描く","寸法の矩形は棚詰めで配置し、全体を描画幅に合わせて縮尺する","文字はすべて XML エスケープして SVG に並べる"],
#  "引数":{},"戻り値":"関数 flowchart_svg と rect_layout_svg の SVG 文字列","副作用":{"ファイル":"なし","外部通信":"なし"}}
import math
from xml.sax.saxutils import escape

# フローチャートの寸法（px）
FC_NODE_W = 220  # 節の幅
FC_NODE_H = 48  # 節の高さ
FC_GAP = 48  # 節と節の縦の間隔
FC_MARGIN = 24  # 余白
FC_TITLE_H = 40  # タイトルの高さ
FC_DETOUR = 32  # 迂回する矢印が右へ張り出す距離
FC_NODE_FILL = "#ffffff"  # 節の塗りつぶし色
FC_STROKE = "#333333"  # 線と枠の色

# 寸法の配置図の定数（px と mm）
LAYOUT_WIDTH = 480  # 描画領域の幅（px）
LAYOUT_MARGIN = 24  # 余白（px）
LAYOUT_TITLE_H = 40  # タイトルの高さ（px）
LAYOUT_GAP_MM = 100  # 矩形どうしの間隔（mm）
LAYOUT_MAX_WIDTH_MM = 2000  # 既定の行の最大幅（mm）
LAYOUT_FILL = "#eef4fb"  # 矩形の塗りつぶし色


# {"責務":{"_check_text":"文字列の値を検査し、不正なら ValueError にする"},
#  "処理":["文字列であるかを確かめる","空でないかを確かめる（空を許す場合は allow_empty）"],
#  "引数":{"value":"検査する値","name":"エラーに出す項目名","allow_empty":"空を許すか（既定は許さない）"},
#  "戻り値":"なし","エラー":"文字列でない、または空の場合は ValueError"}
def _check_text(value, name, allow_empty=False):
    # 文字列の型を確かめる
    if not isinstance(value, str):
        raise ValueError(f"{name} は文字列だけです")
    # 空の扱い: 節のラベルなどは空を拒否する
    if not allow_empty and value == "":
        raise ValueError(f"{name} は空にできません")


# {"責務":{"_check_size":"寸法（mm）が正の有限の数かを検査し、不正なら ValueError にする"},
#  "処理":["bool を除外する（数として扱わない）","数であるかを確かめる","有限で正の値かを確かめる"],
#  "引数":{"value":"検査する寸法","name":"エラーに出す項目名"},
#  "戻り値":"なし","エラー":"bool・数でない・NaN・無限大・0 以下は ValueError"}
def _check_size(value, name):
    # bool は int の一種なので、寸法として扱わないよう除外する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数だけです")
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f"{name} は正の有限の数だけです")


# {"責務":{"_check_flowchart":"フローチャートの節と矢印を検査し、正規化した一覧を返す"},
#  "処理":["節が空でないかを確かめる","節の id の型と重複を確かめる","節のラベルを文字列として確かめる","矢印が 2 または 3 項目で、両端が既存の節 id かを確かめる"],
#  "引数":{"nodes":"節の一覧（(id, ラベル) の列）","arrows":"矢印の一覧（(元の id, 先の id) か (元, 先, 矢印のラベル) の列）"},
#  "戻り値":"(id→ラベル の辞書, 正規化した矢印の列（元, 先, ラベルまたは None）) の組",
#  "エラー":"空・id 重複・ラベル不正・存在しない id・項目数違いは ValueError"}
def _check_flowchart(nodes, arrows):
    # 節が無い図は描けないので拒否する
    if len(nodes) == 0:
        raise ValueError("nodes は空にできません")
    labels = {}
    for node in nodes:
        if len(node) != 2:
            raise ValueError("節は (id, ラベル) の 2 項目です")
        node_id, label = node
        _check_text(node_id, "節の id")
        # 同じ id の節があると矢印の先が決まらないので拒否する
        if node_id in labels:
            raise ValueError(f"節の id が重複しています: {node_id}")
        _check_text(label, "節のラベル")
        labels[node_id] = label
    normalized = []
    for arrow in arrows:
        if len(arrow) not in (2, 3):
            raise ValueError("矢印は (元, 先) か (元, 先, ラベル) です")
        src, dst = arrow[0], arrow[1]
        # 矢印の両端は、定義済みの節 id でなければならない
        if src not in labels or dst not in labels:
            raise ValueError(f"矢印の端が存在しない節です: {src} -> {dst}")
        text = arrow[2] if len(arrow) == 3 else None
        if text is not None:
            _check_text(text, "矢印のラベル", allow_empty=True)
        normalized.append((src, dst, text))
    return labels, normalized


# {"責務":{"flowchart_svg":"節の一覧と矢印の一覧からフローチャートの SVG 文字列を作る"},
#  "処理":["入力を検査する","節を上から順に縦に並べ、節の中央に文字を置く","隣の節への矢印は直線、それ以外は右側の迂回路で描く","タイトルと矢印のラベルを XML エスケープして並べる"],
#  "引数":{"nodes":"節の一覧（(id, ラベル) の列、並びが上からの順番）","arrows":"矢印の一覧（(元, 先) か (元, 先, ラベル) の列）","title":"図のタイトル（空可）"},
#  "戻り値":"SVG の文字列（rect の数は節の件数と同じ）",
#  "エラー":"入力の不正は ValueError（_check_flowchart を参照）",
#  "副作用":{"ファイル":"なし"},
#  "補足":["矢印の描画は、隣の節への矢印を直線、それ以外を右側の迂回路にする","id は SVG に出さず、内部の対応づけにだけ使う"]}
def flowchart_svg(nodes, arrows, title):
    _check_text(title, "title", allow_empty=True)
    labels, normalized = _check_flowchart(nodes, arrows)

    # 節の位置: 上から順に並べ、各節の上端 y を求める
    count = len(nodes)
    width = FC_NODE_W + 2 * FC_MARGIN
    height = FC_TITLE_H + FC_MARGIN * 2 + count * FC_NODE_H + (count - 1) * FC_GAP
    center_x = width / 2
    # 節の id から (中心 y の上端, 並び順) を引けるようにする
    top = {}
    for i, (node_id, _) in enumerate(nodes):
        top[node_id] = (FC_TITLE_H + FC_MARGIN + i * (FC_NODE_H + FC_GAP), i)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">',
        '<defs><marker id="arrowhead" markerWidth="10" markerHeight="7" refX="10" refY="3.5" orient="auto">'
        f'<path d="M0,0 L10,3.5 L0,7 z" fill="{FC_STROKE}"/></marker></defs>',
        f'<text x="{center_x}" y="{FC_TITLE_H / 2 + 6}" text-anchor="middle" font-size="16">{escape(title)}</text>',
    ]

    # 矢印を先に描き、節の枠は後から重ねて線の端が隠れないようにする
    for src, dst, text in normalized:
        src_top, src_index = top[src]
        dst_top, dst_index = top[dst]
        if dst_index == src_index + 1:
            # 隣の節への矢印: 元の節の下端中央から先の節の上端中央へ直線で結ぶ
            x1, y1 = center_x, src_top + FC_NODE_H
            x2, y2 = center_x, dst_top
            d = f"M{x1:.2f},{y1:.2f} L{x2:.2f},{y2:.2f}"
            label_x, label_y = x1 + 6, (y1 + y2) / 2
        else:
            # それ以外（離れた節・戻る矢印・自分自身）は右側の迂回路で結ぶ
            x1 = center_x + FC_NODE_W / 2
            y1 = src_top + FC_NODE_H / 2
            x2 = center_x + FC_NODE_W / 2
            y2 = dst_top + FC_NODE_H / 2
            detour_x = x1 + FC_DETOUR
            d = f"M{x1:.2f},{y1:.2f} H{detour_x:.2f} V{y2:.2f} H{x2:.2f}"
            label_x, label_y = detour_x + 4, (y1 + y2) / 2
        parts.append(
            f'<path d="{d}" fill="none" stroke="{FC_STROKE}" marker-end="url(#arrowhead)"/>'
        )
        # 矢印のラベルは、線のそばに置く
        if text:
            parts.append(
                f'<text x="{label_x:.2f}" y="{label_y:.2f}" font-size="12">{escape(text)}</text>'
            )

    # 節: 枠と中央の文字を描く
    for node_id, label in nodes:
        node_top, _ = top[node_id]
        parts.append(
            f'<rect x="{center_x - FC_NODE_W / 2:.2f}" y="{node_top:.2f}" '
            f'width="{FC_NODE_W}" height="{FC_NODE_H}" rx="6" fill="{FC_NODE_FILL}" stroke="{FC_STROKE}"/>'
        )
        parts.append(
            f'<text x="{center_x:.2f}" y="{node_top + FC_NODE_H / 2 + 5:.2f}" '
            f'text-anchor="middle" font-size="14">{escape(label)}</text>'
        )
    parts.append("</svg>")
    return "".join(parts)


# {"責務":{"_check_pieces":"寸法の一覧（名前・幅・奥行き、mm）を検査する"},
#  "処理":["空でないかを確かめる","名前が文字列かを確かめる","幅と奥行きが正の有限の数かを確かめる","行の最大幅より広い部材を拒否する"],
#  "引数":{"pieces":"(名前, 幅 mm, 奥行き mm) の列","max_width_mm":"行の最大幅（mm）"},
#  "戻り値":"なし","エラー":"空・名前不正・寸法不正・行の最大幅を超える部材は ValueError"}
def _check_pieces(pieces, max_width_mm):
    # 部材が無い図は描けないので拒否する
    if len(pieces) == 0:
        raise ValueError("pieces は空にできません")
    _check_size(max_width_mm, "max_width_mm")
    for piece in pieces:
        if len(piece) != 3:
            raise ValueError("部材は (名前, 幅, 奥行き) の 3 項目です")
        name, width, depth = piece
        _check_text(name, "部材の名前")
        _check_size(width, "幅")
        _check_size(depth, "奥行き")
        # 一つで行の最大幅を超える部材は、どこにも置けないので拒否する
        if width > max_width_mm:
            raise ValueError(f"部材が行の最大幅を超えています: {name}")


# {"責務":{"_pack_rows":"部材を左から棚詰めし、各部材の左上の位置（mm）を求める"},
#  "処理":["行の幅を超えたら次の行へ折り返す","各部材の左上の位置を記録する","全体の幅と高さ（mm）を求める"],
#  "引数":{"pieces":"(名前, 幅 mm, 奥行き mm) の列","max_width_mm":"行の最大幅（mm）"},
#  "戻り値":"(位置の列（名前, x, y, 幅, 奥行き）, 全体の幅 mm, 全体の高さ mm) の組",
#  "副作用":{"ファイル":"なし"}}
def _pack_rows(pieces, max_width_mm):
    placed = []
    x = 0.0
    y = 0.0
    row_depth = 0.0
    total_w = 0.0
    for name, width, depth in pieces:
        # 行に入らなければ、次の行の先頭へ送る
        if x > 0 and x + width > max_width_mm:
            x = 0.0
            y += row_depth + LAYOUT_GAP_MM
            row_depth = 0.0
        placed.append((name, x, y, width, depth))
        x += width + LAYOUT_GAP_MM
        row_depth = max(row_depth, depth)
        # 全体の幅は、各行で使った最も右の端
        total_w = max(total_w, x - LAYOUT_GAP_MM)
    total_h = y + row_depth
    return placed, total_w, total_h


# {"責務":{"rect_layout_svg":"寸法の一覧（mm）から矩形を棚詰めした配置図の SVG 文字列を作る"},
#  "処理":["入力を検査する","部材を棚詰めして mm の位置を求める","全体の幅に合わせて縮尺（px/mm）を決める","矩形と名前・寸法の文字を XML エスケープして並べる"],
#  "引数":{"pieces":"(名前, 幅 mm, 奥行き mm) の列","title":"図のタイトル（空可）","max_width_mm":"行の最大幅（mm）。既定は 2000"},
#  "戻り値":"SVG の文字列（rect の数は部材の件数と同じ）",
#  "エラー":"入力の不正（空・寸法不正・行の最大幅超過・文字列でない名前）は ValueError",
#  "副作用":{"ファイル":"なし"},
#  "補足":["図の高さは配置に合わせて決める（縦横比は縮尺で保つ）","寸法の文字は「幅×奥行き mm」の形で各矩形に入れる"]}
def rect_layout_svg(pieces, title, max_width_mm=LAYOUT_MAX_WIDTH_MM):
    _check_text(title, "title", allow_empty=True)
    _check_pieces(pieces, max_width_mm)
    placed, total_w, total_h = _pack_rows(pieces, max_width_mm)

    # 縮尺: 全体の幅を描画の幅に合わせる（0 で割らないよう、幅が 0 になることは無い）
    avail_w = LAYOUT_WIDTH - 2 * LAYOUT_MARGIN
    scale = avail_w / total_w
    height = LAYOUT_TITLE_H + LAYOUT_MARGIN * 2 + total_h * scale
    width = LAYOUT_WIDTH

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height:.2f}" '
        f'viewBox="0 0 {width} {height:.2f}">',
        f'<text x="{width / 2}" y="{LAYOUT_TITLE_H / 2 + 6}" text-anchor="middle" font-size="16">{escape(title)}</text>',
    ]
    for name, x_mm, y_mm, w_mm, d_mm in placed:
        # 左上の位置と大きさを px に直す（余白とタイトルの分だけずらす）
        x = LAYOUT_MARGIN + x_mm * scale
        y = LAYOUT_TITLE_H + LAYOUT_MARGIN + y_mm * scale
        w = w_mm * scale
        d = d_mm * scale
        parts.append(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{d:.2f}" '
            f'fill="{LAYOUT_FILL}" stroke="{FC_STROKE}"/>'
        )
        # 名前と寸法は矩形の中央に置く
        parts.append(
            f'<text x="{x + w / 2:.2f}" y="{y + d / 2:.2f}" text-anchor="middle" font-size="12">'
            f"{escape(name)}</text>"
        )
        parts.append(
            f'<text x="{x + w / 2:.2f}" y="{y + d / 2 + 14:.2f}" text-anchor="middle" font-size="11">'
            f"{w_mm:g}×{d_mm:g} mm</text>"
        )
    parts.append("</svg>")
    return "".join(parts)
