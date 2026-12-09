# データの検査（Dataset の契約の一部）: 学習の前に、データの形・空の行・重複・ラベルの偏りを確かめる。
# {"責務":{"datacheck":"テキスト・ラベル付き・画像と説明文のデータを検査し、件数と警告を報告する。形が壊れていれば拒否する"},
#  "処理":["データの種類ごとに行を読む","形の誤り（壊れた行・空の文・サイズ）を数える","件数・ラベルの分布・重複・警告を返す"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"読むだけ"}}
import json
import os
from collections import Counter

KINDS = ("text", "labelled", "images", "image_labelled")


# {"責務":{"check_text":"生のテキストのデータを検査する（バイト数・使われた byte の種類・空かどうか）"},
#  "引数":{"path":"テキストのファイル"},"戻り値":{"bytes":"バイト数","distinct_bytes":"使われた byte の種類","lines":"改行の数"},
#  "エラー":"空のファイルは ValueError"}
def check_text(path):
    with open(path, "rb") as f:
        data = f.read()
    if not data:
        raise ValueError("データが空です")
    return {"bytes": len(data), "distinct_bytes": len(set(data)), "lines": data.count(b"\n")}


# {"責務":{"check_labelled":"ラベル<TAB>文 のデータを検査する（壊れた行・空の文・重複・ラベルごとの件数・少なすぎるラベルの警告）"},
#  "処理":["行ごとに TAB で二つに分け、壊れた行を数える","ラベルと文の件数を数える","重複と、件数が 2 未満のラベルを警告にする"],
#  "引数":{"path":"ラベル付きのファイル"},
#  "戻り値":{"rows":"正しい行の数","labels":"ラベルごとの件数","duplicates":"重複した行の数","warnings":"警告の一覧","bad_lines":"壊れた行の番号"},
#  "エラー":"正しい行が一つも無い時は ValueError"}
def check_labelled(path):
    labels, seen, dup, bad = Counter(), set(), 0, []
    with open(path, encoding="utf-8") as f:
        for no, raw in enumerate(f, 1):
            line = raw.rstrip("\n")
            if not line.strip():
                continue
            parts = line.split("\t", 1)
            if len(parts) != 2 or not parts[0] or not parts[1].strip():
                bad.append(no)
                continue
            if line in seen:
                dup += 1
            seen.add(line)
            labels[parts[0]] += 1
    rows = sum(labels.values())
    if rows == 0:
        raise ValueError("正しい行（ラベル<TAB>文）が一つもありません")
    warnings = [f"ラベル {lab} は {n} 件しかありません" for lab, n in sorted(labels.items()) if n < 2]
    return {"rows": rows, "labels": dict(sorted(labels.items())), "duplicates": dup,
            "warnings": warnings, "bad_lines": bad}


# {"責務":{"check_images":"画像と説明文の JSON を検査する（件数・チャネルの揃い・縦横の倍数・空の説明文）"},
#  "処理":["JSON の配列かを確かめる","各組の説明文と画素の形を確かめる","チャネル数の混在と縦横の倍数を見る"],
#  "引数":{"path":"JSON のファイル"},"戻り値":{"examples":"組の数","channels":"1 か 3"},
#  "エラー":"形・チャネルの混在・縦横の誤りは ValueError"}
def check_images(path):
    with open(path, encoding="utf-8") as f:
        rows = json.load(f)
    if not isinstance(rows, list) or not rows:
        raise ValueError("JSON の配列（{pixels, text} の並び）にしてください")
    channels = None
    for i, r in enumerate(rows):
        if not isinstance(r, dict) or not isinstance(r.get("text"), str) or not r["text"].strip():
            raise ValueError(f"{i + 1} 件目: 空でない text が必要です")
        px = r.get("pixels")
        if not isinstance(px, list) or not px or not isinstance(px[0], list) or not px[0]:
            raise ValueError(f"{i + 1} 件目: pixels は行の配列にしてください")
        h, w = len(px), len(px[0])
        if h % 4 or w % 4:
            raise ValueError(f"{i + 1} 件目: 画像の縦横は 4 の倍数にしてください")
        ch = 3 if isinstance(px[0][0], list) else 1
        if channels is None:
            channels = ch
        elif ch != channels:
            raise ValueError("濃淡の画像と色の画像が混ざっています")
    return {"examples": len(rows), "channels": channels}


# {"責務":{"check_image_labelled":"画像とラベルの JSON（{pixels, label}）を検査する（件数・チャネルの揃い・縦横の倍数・ラベルの件数と警告）"},
#  "処理":["JSON の配列かを確かめる","各組のラベルと画素の形を確かめる","チャネルの混在と縦横の倍数を見る","件数が 2 未満のラベルを警告にする"],
#  "引数":{"path":"JSON のファイル"},
#  "戻り値":{"examples":"組の数","channels":"1 か 3","labels":"ラベルごとの件数","warnings":"警告の一覧"},
#  "エラー":"形・チャネルの混在・縦横の誤り・ラベルが 2 種類未満は ValueError"}
def check_image_labelled(path):
    with open(path, encoding="utf-8") as f:
        rows = json.load(f)
    if not isinstance(rows, list) or len(rows) < 2:
        raise ValueError("JSON の配列（2 件以上の {pixels, label}）にしてください")
    channels, labels = None, Counter()
    for i, r in enumerate(rows):
        if not isinstance(r, dict) or not isinstance(r.get("label"), str) or not r["label"]:
            raise ValueError(f"{i + 1} 件目: 空でない label が必要です")
        px = r.get("pixels")
        if not isinstance(px, list) or not px or not isinstance(px[0], list) or not px[0]:
            raise ValueError(f"{i + 1} 件目: pixels は行の配列にしてください")
        h, w = len(px), len(px[0])
        if h % 4 or w % 4:
            raise ValueError(f"{i + 1} 件目: 画像の縦横は 4 の倍数にしてください")
        ch = 3 if isinstance(px[0][0], list) else 1
        if channels is None:
            channels = ch
        elif ch != channels:
            raise ValueError("濃淡の画像と色の画像が混ざっています")
        labels[r["label"]] += 1
    if len(labels) < 2:
        raise ValueError("ラベルは 2 種類以上にしてください")
    warnings = [f"ラベル {lab} は {n} 件しかありません" for lab, n in sorted(labels.items()) if n < 2]
    return {"examples": len(rows), "channels": channels, "labels": dict(sorted(labels.items())), "warnings": warnings}


# {"責務":{"datacheck":"データの種類に応じて検査し、結果を返す（op: dataset_check）"},
#  "引数":{"req":"kind（text・labelled・images）と path"},
#  "戻り値":{"kind":"検査した種類","result":"種類ごとの報告"},
#  "エラー":"未知の種類・データの誤りは ValueError"}
def dataset_check(req):
    kind, path = req.get("kind"), req.get("path")
    if kind not in KINDS:
        raise ValueError("kind は text・labelled・images のどれかにしてください")
    if not isinstance(path, str) or not os.path.isfile(path):
        raise ValueError("path は存在するファイルのパスにしてください")
    if kind == "text":
        result = check_text(path)
    elif kind == "labelled":
        result = check_labelled(path)
    elif kind == "image_labelled":
        result = check_image_labelled(path)
    else:
        result = check_images(path)
    return {"kind": kind, "result": result}
