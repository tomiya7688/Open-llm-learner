# 写真と色の部品（U2205）。写真の一括の名前付け・写真の一覧・顔のぼかし・CMYK の変換・色補正・色の名前・写真付きの商品カタログを作る。
# 名前付けと色の変換は標準ライブラリだけで行い、顔のぼかしだけ Pillow を使う（requirements-image.txt）。顔の検出はしない（利用者が領域を指定する）。
# {"責務":{"photo_tools":"写真と色に関する部品をまとめる（名前付け・一覧・ぼかし・色の変換・補正・色の名前・商品カタログ）"},
#  "処理":["名前付けは計画（旧名と新名の組）を作ってから、衝突を検査して一括で改名する","顔のぼかしは利用者が指定した矩形だけを Pillow でぼかす","CMYK は単純な変換式で求め、印刷用の正確な色管理はしないと明記する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"apply_photo_renames と blur_regions_in_file の呼び出し時だけ書き換える"}}
import html
import os
import re

# 基本色の一覧（名前 → 16 進数の色）。色の名前の既定の一覧で、利用者は palette 引数で別の一覧を渡せる
BASIC_PALETTE = {
    "白": "#FFFFFF",
    "黒": "#000000",
    "灰色": "#808080",
    "赤": "#FF0000",
    "橙": "#FF8000",
    "黄": "#FFFF00",
    "緑": "#00A040",
    "水色": "#00BFFF",
    "青": "#0000FF",
    "紫": "#800080",
    "桃色": "#FFB6C1",
    "茶色": "#8B4513",
}

# 16 進数の色の書式（#RGB か #RRGGBB）
_HEX_PATTERN = re.compile(r"#(?:[0-9A-Fa-f]{3}|[0-9A-Fa-f]{6})")

# 外部の場所を指す参照（http: などの scheme）の形。画像の参照に外部の場所を使わないために検査する
_SCHEME_PATTERN = re.compile(r"[A-Za-z][A-Za-z0-9+.\-]*:")

# ファイル名に使えない文字（区切り記号と制御文字）
_UNSAFE_NAME_PATTERN = re.compile(r"[\\/\x00-\x1f]")


# {"責務":{"_is_int":"値が整数か（bool は整数として扱わない）を判定する"},"引数":{"value":"調べる値"},"戻り値":"整数なら True",
#  "エラー":"なし","副作用":{"ファイル":"なし"}}
def _is_int(value):
    # bool は int の一種だが、数値として扱うと誤りやすいので除外する
    return isinstance(value, int) and not isinstance(value, bool)


# {"責務":{"_is_number":"値が数（int か float）で、bool ではないかを判定する"},"引数":{"value":"調べる値"},"戻り値":"数なら True",
#  "エラー":"なし","副作用":{"ファイル":"なし"}}
def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


# {"責務":{"_check_rgb":"RGB の 3 つの値（0〜255 の整数）を検査して、タプルで返す"},"引数":{"rgb":"(r, g, b) の 3 つの値"},
#  "戻り値":"検査済みの (r, g, b) のタプル","エラー":"3 つの整数でない・範囲外の時は ValueError","副作用":{"ファイル":"なし"}}
def _check_rgb(rgb):
    if not isinstance(rgb, (tuple, list)) or len(rgb) != 3:
        raise ValueError("RGB は 3 つの値（r, g, b）で指定してください")
    for value in rgb:
        if not _is_int(value) or not 0 <= value <= 255:
            raise ValueError("RGB の各値は 0 から 255 の整数で指定してください")
    return (rgb[0], rgb[1], rgb[2])


# {"責務":{"_natural_key":"数字の部分を数として比べる並べ替えの鍵を作る（IMG2 が IMG10 より前に並ぶ）"},"引数":{"name":"ファイル名"},
#  "戻り値":"比較に使う要素の列","エラー":"なし","副作用":{"ファイル":"なし"}}
def _natural_key(name):
    # 偶数番目は文字列、奇数番目は数字の部分になる（分割の結果の並びを保つ）
    parts = re.split(r"(\d+)", name)
    return [int(part) if i % 2 else part.lower() for i, part in enumerate(parts)]


# {"責務":{"_check_name":"ファイル名（区切り記号を含まない名前）を検査する"},"引数":{"name":"検査するファイル名"},
#  "戻り値":"なし","エラー":"文字列でない・空・区切り記号を含む・. と .. の時は ValueError","副作用":{"ファイル":"なし"}}
def _check_name(name):
    if not isinstance(name, str) or name in ("", ".", "..") or _UNSAFE_NAME_PATTERN.search(name):
        raise ValueError("ファイル名が不正です: 区切り記号や空の名前は使えません")


# {"責務":{"hex_to_rgb":"16 進数の色（#RGB か #RRGGBB）を RGB の値に変える"},"引数":{"text":"16 進数の色の文字列"},
#  "戻り値":"(r, g, b) の整数のタプル（各 0〜255）","エラー":"書式が違う時は ValueError","副作用":{"ファイル":"なし"}}
def hex_to_rgb(text):
    if not isinstance(text, str) or not _HEX_PATTERN.fullmatch(text):
        raise ValueError("16 進数の色（#RGB か #RRGGBB）で指定してください")
    body = text[1:]
    # 3 桁の書式は各桁を 2 つ並べて 6 桁にする（#F80 は #FF8800 と同じ）
    if len(body) == 3:
        body = "".join(ch * 2 for ch in body)
    return (int(body[0:2], 16), int(body[2:4], 16), int(body[4:6], 16))


# {"責務":{"rgb_to_hex":"RGB の値を大文字の 16 進数の色（#RRGGBB）に変える"},"引数":{"rgb":"(r, g, b) の 3 つの値（0〜255 の整数）"},
#  "戻り値":"#RRGGBB の文字列","エラー":"範囲外の時は ValueError","副作用":{"ファイル":"なし"}}
def rgb_to_hex(rgb):
    r, g, b = _check_rgb(rgb)
    return "#{:02X}{:02X}{:02X}".format(r, g, b)


# {"責務":{"rgb_to_cmyk":"RGB の色を CMYK（百分率）に単純な式で変える。印刷用の正確な色管理はしない"},
#  "処理":["RGB を 0〜1 に直す","K = 1 − max(R, G, B) を求める","K が 1（黒）の時は C・M・Y を 0 にする","それ以外は (1 − 値 − K) ÷ (1 − K) で C・M・Y を求める"],
#  "引数":{"rgb":"(r, g, b) の 3 つの値（0〜255 の整数）"},
#  "戻り値":"(c, m, y, k) の百分率（小数第 1 位に丸めた float）","エラー":"範囲外の時は ValueError",
#  "副作用":{"ファイル":"なし"},"補足":"印刷の色（ICC プロファイルなど）は考慮しない。見本の目安として使う"}
def rgb_to_cmyk(rgb):
    r, g, b = (v / 255 for v in _check_rgb(rgb))
    k = 1 - max(r, g, b)
    if k >= 1:
        # 純粋な黒は C・M・Y を 0 にして、割り算を避ける
        c = m = y = 0.0
    else:
        c = (1 - r - k) / (1 - k)
        m = (1 - g - k) / (1 - k)
        y = (1 - b - k) / (1 - k)
    # 浮動小数の誤差で負の 0 にならないよう、0 未満は 0 にする
    return tuple(round(max(0.0, v) * 100, 1) for v in (c, m, y, k))


# {"責務":{"correct_color":"明るさとコントラストの係数で RGB の色を補正する"},
#  "処理":["各値から中央値 128 を引き、コントラストの係数を掛けて 128 を足す","明るさの係数を掛ける","0〜255 に丸めて整数にする"],
#  "引数":{"rgb":"(r, g, b) の 3 つの値","brightness":"明るさの係数（1.0 で変えない、0 以上）","contrast":"コントラストの係数（1.0 で変えない、0 以上）"},
#  "戻り値":"補正した (r, g, b) の整数のタプル","エラー":"係数が数でない・負の時は ValueError","副作用":{"ファイル":"なし"}}
def correct_color(rgb, brightness=1.0, contrast=1.0):
    r, g, b = _check_rgb(rgb)
    for factor in (brightness, contrast):
        if not _is_number(factor) or factor < 0:
            raise ValueError("補正の係数は 0 以上の数で指定してください")

    def adjust(value):
        # 中央値 128 を基準にコントラストを変え、その後に明るさを掛ける
        x = ((value - 128) * contrast + 128) * brightness
        return max(0, min(255, round(x)))

    return (adjust(r), adjust(g), adjust(b))


# {"責務":{"nearest_color_name":"RGB の色に最も近い色の名前を一覧から探す（RGB 空間の距離）"},
#  "処理":["一覧の各色の 16 進数を RGB に直す","各色との距離（二乗の和の平方根）を求める","最も近い色の名前と距離を返す（同じ距離なら一覧の先の色）"],
#  "引数":{"rgb":"(r, g, b) の 3 つの値","palette":"色の名前 → 16 進数の色の辞書（省略時は BASIC_PALETTE）"},
#  "戻り値":"(色の名前, 距離) のタプル","エラー":"一覧が空・色の書式が不正・RGB が範囲外の時は ValueError","副作用":{"ファイル":"なし"}}
def nearest_color_name(rgb, palette=None):
    target = _check_rgb(rgb)
    if palette is None:
        palette = BASIC_PALETTE
    if not isinstance(palette, dict) or not palette:
        raise ValueError("色の一覧は空でない辞書で指定してください")

    best_name = None
    best_distance = None
    for name, text in palette.items():
        if not isinstance(name, str) or not name:
            raise ValueError("色の名前は空でない文字列で指定してください")
        candidate = hex_to_rgb(text)
        distance = sum((a - b) ** 2 for a, b in zip(target, candidate)) ** 0.5
        # 距離が小さい色を選ぶ（同じ距離なら先に並んだ色を残す）
        if best_distance is None or distance < best_distance:
            best_name = name
            best_distance = distance
    return (best_name, round(best_distance, 1))


# {"責務":{"plan_photo_names":"写真のファイル名を「接頭語_連番.拡張子」の新しい名前に変える計画（旧名と新名の組）を作る"},
#  "処理":["名前の書式と重複を検査する","sort_names が真なら数字を数として自然順に並べる","並べた順に連番を振り、拡張子は元のまま残す"],
#  "引数":{"names":"ファイル名の列","prefix":"接頭語（区切り記号や空は不可）","start":"最初の連番（0 以上の整数、既定 1）",
#         "width":"連番の桁数（1 以上の整数、既定 3）","sort_names":"自然順に並べるか（既定 True）"},
#  "戻り値":"(旧名, 新名) の組のリスト","エラー":"名前が不正・重複・引数が不正の時は ValueError","副作用":{"ファイル":"なし（計画を作るだけ）"}}
def plan_photo_names(names, prefix, start=1, width=3, sort_names=True):
    if not isinstance(prefix, str) or not prefix.strip() or _UNSAFE_NAME_PATTERN.search(prefix):
        raise ValueError("接頭語は空でない文字列で、区切り記号を含まないように指定してください")
    if not _is_int(start) or start < 0 or not _is_int(width) or width < 1:
        raise ValueError("連番の開始は 0 以上、桁数は 1 以上の整数で指定してください")
    if not isinstance(names, (list, tuple)):
        raise ValueError("ファイル名は列で指定してください")
    for name in names:
        _check_name(name)
    if len(set(names)) != len(names):
        raise ValueError("同じ名前のファイルが重複しています")

    ordered = sorted(names, key=_natural_key) if sort_names else list(names)
    pairs = []
    for index, old in enumerate(ordered):
        # 拡張子は元の名前から取り、連番は開始値から順に振る
        extension = os.path.splitext(old)[1]
        new = "{}_{:0{}d}{}".format(prefix, start + index, width, extension)
        pairs.append((old, new))
    return pairs


# {"責務":{"_unused_temp_name":"改名の途中で使う、まだ存在しない一時的な名前を作る"},"引数":{"directory":"フォルダ","index":"番号"},
#  "戻り値":"存在しない一時的なファイル名","エラー":"なし","副作用":{"ファイル":"なし（名前を作るだけ）"}}
def _unused_temp_name(directory, index):
    # 既存の名前と衝突しないよう、番号を増やしながら探す
    suffix = 0
    while True:
        candidate = ".rename-tmp-{}-{}".format(index, suffix)
        if not os.path.exists(os.path.join(directory, candidate)):
            return candidate
        suffix += 1


# {"責務":{"apply_photo_renames":"計画（旧名と新名の組）どおりに、フォルダ内のファイルを一括で改名する"},
#  "処理":["旧名がすべて存在するファイルかを検査する","新名が重複せず、改名対象でない既存のファイルと衝突しないかを検査する","一度一時的な名前に移してから新名に直す（新旧の名前が入れ替わる場合も壊さない）"],
#  "引数":{"directory":"ファイルのあるフォルダ","pairs":"(旧名, 新名) の組のリスト（plan_photo_names の戻り値）"},
#  "戻り値":"改名した (旧名, 新名) の組のリスト","エラー":"検査に失敗した時は ValueError（改名は行わない）",
#  "副作用":{"ファイル":"フォルダ内のファイル名を変える"}}
def apply_photo_renames(directory, pairs):
    if not os.path.isdir(directory):
        raise ValueError("フォルダが見つかりません")
    for old, new in pairs:
        _check_name(old)
        _check_name(new)
    olds = [old for old, _ in pairs]
    news = [new for _, new in pairs]
    if len(set(news)) != len(news):
        raise ValueError("新しい名前が重複しています")
    for old in olds:
        if not os.path.isfile(os.path.join(directory, old)):
            raise ValueError("改名する元のファイルがありません: " + old)
    # 改名の対象外の既存ファイルと衝突する新名は、改名を始める前に止める
    moving = set(olds)
    for new in news:
        if new not in moving and os.path.exists(os.path.join(directory, new)):
            raise ValueError("新しい名前のファイルが既にあります: " + new)

    # 第 1 段階: いったん一時的な名前に移す（新旧の名前が入れ替わる場合に備える）
    temps = []
    for index, old in enumerate(olds):
        temp = _unused_temp_name(directory, index)
        os.rename(os.path.join(directory, old), os.path.join(directory, temp))
        temps.append(temp)
    # 第 2 段階: 一時的な名前から新しい名前に直す
    for temp, new in zip(temps, news):
        os.rename(os.path.join(directory, temp), os.path.join(directory, new))
    return list(pairs)


# {"責務":{"make_photo_list":"写真の情報の列から、番号・ファイル名・幅×高さ・撮影日の表（Markdown）を作る"},
#  "処理":["各項目の名前・幅・高さを検査する","ファイル名と撮影日の | と改行を表の書式に合わせて直す","番号付きの表と合計の行を作る"],
#  "引数":{"photos":"辞書の列。各辞書は name（文字列）、width・height（1 以上の整数）、taken（撮影日の文字列、省略可）を持つ"},
#  "戻り値":"Markdown の表の文字列（末尾に合計の行）","エラー":"項目が不正な時は ValueError","副作用":{"ファイル":"なし"}}
def make_photo_list(photos):
    if not isinstance(photos, (list, tuple)):
        raise ValueError("写真の一覧は列で指定してください")
    lines = ["| 番号 | ファイル名 | 幅×高さ | 撮影日 |", "| --- | --- | --- | --- |"]
    for number, photo in enumerate(photos, start=1):
        if not isinstance(photo, dict):
            raise ValueError("写真の項目は辞書で指定してください")
        name = photo.get("name")
        width = photo.get("width")
        height = photo.get("height")
        taken = photo.get("taken", "")
        if not isinstance(name, str) or not name:
            raise ValueError("ファイル名は空でない文字列で指定してください")
        if not _is_int(width) or not _is_int(height) or width < 1 or height < 1:
            raise ValueError("幅と高さは 1 以上の整数で指定してください")
        if not isinstance(taken, str):
            raise ValueError("撮影日は文字列で指定してください")
        # 表のセルを壊す | と改行は、表示できる形に直す
        cell_name = name.replace("|", "\\|").replace("\n", " ")
        cell_taken = taken.replace("|", "\\|").replace("\n", " ")
        lines.append("| {} | {} | {}×{} | {} |".format(number, cell_name, width, height, cell_taken))
    lines.append("")
    lines.append("合計 {} 枚".format(len(photos)))
    return "\n".join(lines)


# {"責務":{"_pillow":"Pillow の Image と ImageFilter を読み込む（未導入なら分かりやすいエラーにする）"},"引数":{},
#  "戻り値":"(Image モジュール, ImageFilter モジュール)","エラー":"Pillow が無い時は ImportError",
#  "副作用":{"ファイル":"なし"}}
def _pillow():
    try:
        from PIL import Image, ImageFilter
    except ImportError as exc:
        raise ImportError("顔のぼかしには Pillow が必要です（requirements-image.txt を入れてください）") from exc
    return Image, ImageFilter


# {"責務":{"_check_regions":"ぼかす矩形（x, y, 幅, 高さ）を検査して、(左, 上, 右, 下) の列にする"},
#  "引数":{"regions":"(x, y, 幅, 高さ) の列","width":"画像の幅","height":"画像の高さ"},
#  "戻り値":"(左, 上, 右, 下) の列","エラー":"形式が不正・画像の外の時は ValueError","副作用":{"ファイル":"なし"}}
def _check_regions(regions, width, height):
    if not isinstance(regions, (list, tuple)):
        raise ValueError("領域は列で指定してください")
    boxes = []
    for region in regions:
        if not isinstance(region, (list, tuple)) or len(region) != 4 or not all(_is_int(v) for v in region):
            raise ValueError("領域は (x, y, 幅, 高さ) の 4 つの整数で指定してください")
        x, y, w, h = region
        # 画像の外にはみ出す領域は、利用者の指定の誤りとして止める
        if x < 0 or y < 0 or w <= 0 or h <= 0 or x + w > width or y + h > height:
            raise ValueError("領域が画像の外にあります")
        boxes.append((x, y, x + w, y + h))
    return boxes


# {"責務":{"blur_regions":"指定した矩形の部分だけを、ガウスぼかしでぼかした新しい画像を返す（顔の検出はしない）"},
#  "処理":["画像と領域と半径を検査する","元の画像をコピーして、各領域を切り出してぼかす","ぼかした部分を元の位置に貼り戻す"],
#  "引数":{"image":"PIL の Image","regions":"ぼかす矩形 (x, y, 幅, 高さ) の列（画像の中の座標、空の列なら変えない）",
#         "radius":"ぼかしの半径（0 より大きい数、既定 12）"},
#  "戻り値":"ぼかした新しい PIL の Image（入力は変えない）","エラー":"Pillow が無い・画像や領域や半径が不正の時は ValueError か ImportError",
#  "副作用":{"ファイル":"なし"}}
def blur_regions(image, regions, radius=12):
    Image, ImageFilter = _pillow()
    if not isinstance(image, Image.Image):
        raise ValueError("画像は PIL の Image で指定してください")
    if not _is_number(radius) or radius <= 0:
        raise ValueError("ぼかしの半径は 0 より大きい数で指定してください")
    boxes = _check_regions(regions, image.width, image.height)

    # 入力は変えず、コピーの上でぼかす
    result = image.copy()
    for box in boxes:
        # 領域だけを切り出し、ぼかしてから同じ位置に貼り戻す
        blurred = result.crop(box).filter(ImageFilter.GaussianBlur(radius))
        result.paste(blurred, box[:2])
    return result


# {"責務":{"blur_regions_in_file":"画像ファイルを読み、指定した矩形をぼかして別のファイルに保存する"},
#  "処理":["画像を開き、扱えない色の形式なら RGB に直す","blur_regions でぼかす","保存先の拡張子の形式で保存する"],
#  "引数":{"src":"読み込む画像ファイルのパス","dst":"保存先のパス（拡張子で形式を決める）","regions":"ぼかす矩形 (x, y, 幅, 高さ) の列",
#         "radius":"ぼかしの半径（既定 12）"},
#  "戻り値":"保存先のパス（dst）","エラー":"ファイルが読めない・Pillow が無い・引数が不正の時は例外",
#  "副作用":{"ファイル":"dst に画像を保存する（dst が既にあれば上書き）"}}
def blur_regions_in_file(src, dst, regions, radius=12):
    Image, _ = _pillow()
    with Image.open(src) as opened:
        image = opened.copy()
    # 保存できない色の形式（パレット形式など）は RGB に直してから処理する
    if image.mode not in ("RGB", "RGBA", "L"):
        image = image.convert("RGB")
    result = blur_regions(image, regions, radius)
    result.save(dst)
    return dst


# {"責務":{"build_catalog_html":"商品の一覧から、写真付きの商品カタログ（1 つの HTML 文書）を作る"},
#  "処理":["題名と各商品の項目を検査する","写真の参照は相対パスだけ許し、外部の場所を指す参照は拒否する","値を HTML の文字にエスケープして並べる"],
#  "引数":{"title":"カタログの題名（空でない文字列）","items":"商品の辞書の列。各辞書は name・price（文字列）・image（写真の相対パス）・description（文字列）を持つ"},
#  "戻り値":"HTML の文字列","エラー":"項目が不正・写真の参照が外部や絶対パスの時は ValueError",
#  "副作用":{"ファイル":"なし（文字列を返すだけ）"}}
def build_catalog_html(title, items):
    if not isinstance(title, str) or not title.strip():
        raise ValueError("カタログの題名は空でない文字列で指定してください")
    if not isinstance(items, (list, tuple)):
        raise ValueError("商品の一覧は列で指定してください")

    cards = []
    for item in items:
        if not isinstance(item, dict):
            raise ValueError("商品の項目は辞書で指定してください")
        name = item.get("name")
        price = item.get("price", "")
        image = item.get("image")
        description = item.get("description", "")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("商品名は空でない文字列で指定してください")
        for text in (price, description):
            if not isinstance(text, str):
                raise ValueError("価格と説明は文字列で指定してください")
        if not isinstance(image, str) or not image:
            raise ValueError("写真のパスは空でない文字列で指定してください")
        # 絶対パス・外部の場所・親フォルダへの移動を含む参照は、カタログの外に出るので拒否する
        if image.startswith("/") or _SCHEME_PATTERN.match(image) or ".." in image.split("/"):
            raise ValueError("写真は相対パスで、フォルダの外を指さないように指定してください")
        cards.append(
            '<li class="item"><img src="{}" alt="{}"><h2>{}</h2><p class="price">{}</p><p>{}</p></li>'.format(
                html.escape(image, quote=True),
                html.escape(name, quote=True),
                html.escape(name),
                html.escape(price),
                html.escape(description),
            )
        )

    style = (
        "body{font-family:sans-serif;margin:2em}"
        ".catalog{list-style:none;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:1em}"
        ".item img{width:100%;height:auto}"
    )
    return (
        '<!DOCTYPE html>\n<html lang="ja">\n<head>\n<meta charset="utf-8">\n'
        "<title>{title}</title>\n<style>{style}</style>\n</head>\n<body>\n"
        '<h1>{title}</h1>\n<ul class="catalog">\n{cards}\n</ul>\n</body>\n</html>\n'
    ).format(title=html.escape(title), style=style, cards="\n".join(cards))
