# 表の一列（ラベル）と一列（数値）から、棒グラフの SVG 文字列を作る（U1914）。標準ライブラリだけを使う。
# {"責務":{"chart_svg":"表の値から棒グラフの SVG を作る純粋な関数を提供する"},
#  "処理":["入力を検査する（長さ・空・有限の数・文字列）","最大値に合わせて棒の高さを決める","タイトルとラベルを XML エスケープして SVG に並べる"],
#  "引数":{},"戻り値":"関数 bar_chart_svg の文字列","副作用":{"ファイル":"なし"}}
import math
from xml.sax.saxutils import escape

WIDTH = 480  # 描画領域の幅（px）
HEIGHT = 300  # 描画領域の高さ（px）
MARGIN = 40  # 余白（px）
TITLE_Y = 24  # タイトルの基準線の y 座標
BAR_FILL = "#4a7fb5"  # 棒の塗りつぶし色


# {"責務":{"_check_inputs":"棒グラフの入力を検査し、不正なら ValueError にする"},
#  "処理":["空・長さ違いを拒否する","ラベルが文字列かを確かめる","値が有限の数（bool を除く）かを確かめる"],
#  "引数":{"labels":"ラベルの列","values":"数値の列"},"戻り値":"なし",
#  "エラー":"空、長さ違い、文字列でないラベル、有限でない数値は ValueError"}
def _check_inputs(labels, values):
    # 件数の検査: 空の入力と長さ違いは描けないので拒否する
    if len(labels) == 0 or len(values) == 0:
        raise ValueError("labels と values は空にできません")
    if len(labels) != len(values):
        raise ValueError("labels と values の長さが違います")
    for label in labels:
        if not isinstance(label, str):
            raise ValueError("ラベルは文字列だけです")
    for value in values:
        # bool は int の一種なので、数として扱わないよう除外する
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("値は数だけです")
        if not math.isfinite(value):
            raise ValueError("値は有限の数だけです（NaN や無限大は不可）")


# {"責務":{"bar_chart_svg":"表の一列と一列から棒グラフの SVG 文字列を作る"},
#  "処理":["入力を検査する","最大の絶対値で縦の縮尺を決める","棒・ラベル・タイトルを並べて SVG を組み立てる"],
#  "引数":{"labels":"棒のラベル（文字列の列）","values":"棒の値（有限の数の列）","title":"図のタイトル（文字列）"},
#  "戻り値":"SVG の文字列（rect の数は values の件数と同じ）",
#  "エラー":"空・長さ違い・NaN・無限大・文字列でないラベルは ValueError",
#  "副作用":{"ファイル":"なし"}}
def bar_chart_svg(labels, values, title):
    _check_inputs(labels, values)
    # 縮尺: 絶対値の最大を描画高さに合わせる。全部 0 のときは 1 として割り算を避ける
    peak = max(abs(v) for v in values)
    scale = (HEIGHT - 2 * MARGIN) / (peak if peak > 0 else 1)
    # 基準線の y 座標（棒はここから上または下に伸びる）
    baseline = HEIGHT - MARGIN
    slot = (WIDTH - 2 * MARGIN) / len(values)
    bar_width = slot * 0.6

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" '
        f'viewBox="0 0 {WIDTH} {HEIGHT}">',
        f'<text x="{WIDTH / 2}" y="{TITLE_Y}" text-anchor="middle" font-size="16">{escape(title)}</text>',
    ]
    for i, (label, value) in enumerate(zip(labels, values)):
        # 棒の左端と中心: 各区画の中央に置く
        x = MARGIN + i * slot + (slot - bar_width) / 2
        h = abs(value) * scale
        # 正の値は基準線の上、負の値は基準線の下に描く
        y = baseline - h if value >= 0 else baseline
        parts.append(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{bar_width:.2f}" height="{h:.2f}" fill="{BAR_FILL}"/>'
        )
        # ラベルは棒の下の中央に置く
        parts.append(
            f'<text x="{x + bar_width / 2:.2f}" y="{baseline + 16}" text-anchor="middle" font-size="12">'
            f"{escape(label)}</text>"
        )
    parts.append("</svg>")
    return "".join(parts)
