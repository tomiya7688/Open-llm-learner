# Dataset の事前検査（Preflight）。ラベル付きの行（ラベル<TAB>文）が、学習に使える形かを学習の前に確かめる。
# {"責務":{"preflight":"データの形式・空の入力と正解・重複・ラベルの偏り・学習と評価の重なり（漏えい）を検査し、報告を返す"},
#  "処理":["データを読み、行ごとに形式を確かめる","空の正解・空の文・タブの無い行を、阻害する誤りとして数える","同じ行の重複と、少ない件数のラベルを警告として数える","参照データがあれば、評価の文が学習の文と一致する数を数える"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし（読むだけ）"}}
import collections
import os

import datasets  # フォルダの検査（preflight_folder）と、フォルダの連結読込み（open_dataset）を使う（U351）

MAX_TEXT_CHARS = 2000
MIN_PER_LABEL = 2
MAX_ISSUES = 20


# {"責務":{"read_lines":"データのファイルまたはフォルダを読み、空行を除いた行の一覧を返す"},
#  "処理":["パスがフォルダなら、datasets.preflight_folder で存在・フォルダ・使えるファイルの有無を確かめ、学習と同じ連結でフォルダの中身を読む","それ以外は、ファイルとして読む（従来の挙動）"],
#  "引数":{"path":"データのファイルまたはフォルダのパス"},"戻り値":"行の一覧",
#  "エラー":"読めない・空の時は ValueError。フォルダの検査で ValueError になった時は、その理由を含めて ValueError にする"}
def read_lines(path):
    if not isinstance(path, str) or not path:
        raise ValueError("dataset は空でない文字列で指定してください")
    if os.path.isdir(path):
        try:
            datasets.preflight_folder(path)
        except ValueError as exc:
            raise ValueError(f"データのフォルダを検査できません: {exc}") from exc
        try:
            with datasets.open_dataset(path) as f:
                lines = [ln.rstrip("\n") for ln in f if ln.strip()]
        except (OSError, UnicodeDecodeError, ValueError) as exc:
            raise ValueError(f"データを読めません: {exc}") from exc
        if not lines:
            raise ValueError("データが空です")
        return lines
    try:
        with open(path, encoding="utf-8") as f:
            lines = [ln.rstrip("\n") for ln in f if ln.strip()]
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError(f"データを読めません: {exc}") from exc
    if not lines:
        raise ValueError("データが空です")
    return lines


# {"責務":{"split_row":"1 行をラベルと文に分ける。形式が違えば None を返す"},"引数":{"line":"1 行"},"戻り値":"(ラベル, 文) または None","エラー":"なし"}
def split_row(line):
    if "\t" not in line:
        return None
    label, text = line.split("\t", 1)
    return label, text


# {"責務":{"preflight":"データを検査し、報告の辞書を返す（op: preflight）"},
#  "引数":{"req":"dataset（学習データのパス）・reference（任意。評価データのパス）・max_bytes（任意。文の UTF-8 バイト数の上限）・max_tokens（任意。token 数の上限。tokenizer_dir が要る）"},
#  "戻り値":{"ok":"阻害する誤りが無いか","rows":"行数","labels":"ラベルごとの件数","errors":"阻害する誤り（最大 20 件）","warnings":"警告（最大 20 件）","duplicates":"重複した行の数","leaked":"評価の文が学習の文と一致する数（reference 無しは null）"},
#  "エラー":"データを読めない・空・パスが不正な時は ValueError（INVALID_INPUT）"}
def preflight(req, count_tokens=None):
    lines = read_lines(req.get("dataset"))
    max_tokens = req.get("max_tokens")
    if max_tokens is not None and (not isinstance(max_tokens, int) or isinstance(max_tokens, bool) or max_tokens < 1):
        raise ValueError("max_tokens は 1 以上の整数で指定してください")
    if max_tokens is not None and count_tokens is None:
        raise ValueError("max_tokens には tokenizer_dir（BPE の成果物）が必要です")
    max_bytes = req.get("max_bytes")
    if max_bytes is not None and (not isinstance(max_bytes, int) or isinstance(max_bytes, bool) or max_bytes < 1):
        raise ValueError("max_bytes は 1 以上の整数で指定してください")
    errors, warnings = [], []
    labels = collections.Counter()
    seen = collections.Counter()
    train_texts = set()
    for n, line in enumerate(lines, 1):
        row = split_row(line)
        if row is None:
            errors.append(f"{n} 行目: ラベル<TAB>文 の形ではありません")
            continue
        label, text = row
        if not label.strip():
            errors.append(f"{n} 行目: 正解（ラベル）が空です")
            continue
        if not text.strip():
            errors.append(f"{n} 行目: 文が空です")
            continue
        if max_tokens is not None and count_tokens(text) > max_tokens:
            errors.append(f"{n} 行目: 文が {max_tokens} token を超えています（系列長の上限）")
        if max_bytes is not None and len(text.encode("utf-8")) > max_bytes:
            errors.append(f"{n} 行目: 文が {max_bytes} バイトを超えています（系列長の上限）")
        if len(text) > MAX_TEXT_CHARS:
            errors.append(f"{n} 行目: 文が {MAX_TEXT_CHARS} 字を超えています")
        labels[label] += 1
        seen[(label, text)] += 1
        train_texts.add(text)
    duplicates = sum(c - 1 for c in seen.values() if c > 1)
    if duplicates:
        warnings.append(f"同じ行が {duplicates} 個あります（学習の偏りの原因になります）")
    for label, count in sorted(labels.items()):
        if count < MIN_PER_LABEL:
            warnings.append(f"ラベル「{label}」の件数が {count} 件で少なすぎます")
    leaked = None
    ref = req.get("reference")
    if ref is not None:
        ref_lines = read_lines(ref)
        ref_texts = [r[1] for r in (split_row(ln) for ln in ref_lines) if r is not None]
        leaked = sum(1 for t in ref_texts if t in train_texts)
        if leaked:
            warnings.append(f"評価の文 {leaked} 件が学習の文と一致しています（評価が甘くなります）")
    return {
        "ok": not errors,
        "rows": len(lines),
        "labels": dict(sorted(labels.items())),
        "errors": errors[:MAX_ISSUES],
        "warnings": warnings[:MAX_ISSUES],
        "duplicates": duplicates,
        "leaked": leaked,
    }
