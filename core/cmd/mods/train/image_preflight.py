# 画像付きデータ（img2txt）の事前検査。{"pixels": 画像, "text": 説明} の一覧が、学習に使える形かを学習の前に確かめる。
# {"責務":{"image_preflight":"画像の形（矩形・0〜255・4 の倍数）、チャネル数の一致、説明の空・重複を検査し、報告を返す"},
#  "処理":["データを読み、各行の画像と説明の形を確かめる","阻害する誤り（ok を false にする）と警告を分けて数える","チャネル数（濃淡 1・色 3）が全行で一致するかを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし（読むだけ）"}}
import collections
import json

PATCH = 4
MAX_ISSUES = 20
VALUE_MIN, VALUE_MAX = 0, 255


# {"責務":{"shape_of":"画像の配列の大きさを返す。矩形でなければ None"},"引数":{"pixels":"画像の配列"},"戻り値":"(縦, 横, チャネル数) または None","エラー":"なし"}
def shape_of(pixels):
    if not isinstance(pixels, list) or not pixels or not isinstance(pixels[0], list) or not pixels[0]:
        return None
    h, w = len(pixels), len(pixels[0])
    first = pixels[0][0]
    if isinstance(first, list):
        ch = len(first)
        for row in pixels:
            if not isinstance(row, list) or len(row) != w:
                return None
            for px in row:
                if not isinstance(px, list) or len(px) != ch:
                    return None
        return h, w, ch
    for row in pixels:
        if not isinstance(row, list) or len(row) != w:
            return None
    return h, w, 1


# {"責務":{"values_ok":"画素の値がすべて 0〜255 の整数か確かめる"},"引数":{"pixels":"画像の配列"},"戻り値":"真偽値","エラー":"なし"}
def values_ok(pixels):
    def ok(v):
        return isinstance(v, int) and not isinstance(v, bool) and VALUE_MIN <= v <= VALUE_MAX
    for row in pixels:
        for px in row:
            vals = px if isinstance(px, list) else [px]
            if not all(ok(v) for v in vals):
                return False
    return True


# {"責務":{"image_preflight":"画像付きデータを検査し、報告の辞書を返す（op: image_preflight）"},
#  "引数":{"req":"dataset（JSON の一覧のパス）"},
#  "戻り値":{"ok":"阻害する誤りが無いか","rows":"行数","channels":"チャネル数（全行で一致した時）","errors":"阻害する誤り（最大 20 件）","warnings":"警告（最大 20 件）","duplicates":"同じ説明の行の数"},
#  "エラー":"データを読めない・JSON の一覧でない時は ValueError（INVALID_INPUT）"}
def image_preflight(req):
    path = req.get("dataset")
    if not isinstance(path, str) or not path:
        raise ValueError("dataset は空でない文字列で指定してください")
    try:
        with open(path, encoding="utf-8") as f:
            rows = json.load(f)
    except (OSError, ValueError) as exc:
        raise ValueError(f"データを読めません: {exc}") from exc
    if not isinstance(rows, list) or not rows:
        raise ValueError("データは空でない JSON の一覧にしてください")
    errors, warnings = [], []
    channels = set()
    texts = collections.Counter()
    for n, row in enumerate(rows, 1):
        if not isinstance(row, dict):
            errors.append(f"{n} 件目: 行が {{pixels, text}} の形ではありません")
            continue
        text = row.get("text")
        if not isinstance(text, str) or not text.strip():
            errors.append(f"{n} 件目: 説明（text）が空です")
        else:
            texts[text] += 1
        shape = shape_of(row.get("pixels"))
        if shape is None:
            errors.append(f"{n} 件目: 画像が矩形の二次元（または色の三次元）ではありません")
            continue
        h, w, ch = shape
        if h % PATCH or w % PATCH:
            errors.append(f"{n} 件目: 画像の大きさ {h}×{w} は {PATCH} の倍数にしてください")
        if not values_ok(row["pixels"]):
            errors.append(f"{n} 件目: 画素の値は {VALUE_MIN}〜{VALUE_MAX} の整数にしてください")
        channels.add(ch)
    if len(channels) > 1:
        errors.append("濃淡（1）と色（3）が混ざっています。一つの学習では一方に揃えてください")
    duplicates = sum(c - 1 for c in texts.values() if c > 1)
    if duplicates:
        warnings.append(f"同じ説明が {duplicates} 件あります（学習の偏りの原因になります）")
    return {
        "ok": not errors,
        "rows": len(rows),
        "channels": (channels.pop() if len(channels) == 1 else None),
        "errors": errors[:MAX_ISSUES],
        "warnings": warnings[:MAX_ISSUES],
        "duplicates": duplicates,
    }
