# データの分割（train / validation / test）の検査。三つのデータの件数を数え、分割どうしの同じ行（重なり）を数える。
# {"責務":{"split_check":"train・validation・test の件数と、分割どうしの重なりを数え、学習の前に漏えいを止める"},
#  "処理":["三つの分割を読み、件数を数える","同じ行（ラベルと文の組）が二つの分割に現れる数を、組ごとに数える","train と test・validation と test の重なりは阻害する誤りにする"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし（読むだけ）"}}
import itertools

SPLITS = ("train", "validation", "test")
BLOCKING = {("train", "test"), ("validation", "test"), ("train", "validation")}
MAX_ISSUES = 20


# {"責務":{"read_set":"分割のファイルを読み、行の集合と件数を返す"},"引数":{"path":"ファイルのパス"},"戻り値":"(集合, 件数)","エラー":"読めない・空の時は ValueError"}
def read_set(path):
    if not isinstance(path, str) or not path:
        raise ValueError("分割のパスは空でない文字列にしてください")
    try:
        with open(path, encoding="utf-8") as f:
            lines = [ln.rstrip("\n") for ln in f if ln.strip()]
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError(f"データを読めません: {exc}") from exc
    if not lines:
        raise ValueError("データが空です")
    return set(lines), len(lines)


# {"責務":{"split_check":"三つの分割を検査し、報告の辞書を返す（op: split_check）"},
#  "引数":{"req":"train・validation・test（ファイルのパス。validation は省略可）"},
#  "戻り値":{"ok":"阻害する誤りが無いか","counts":"分割ごとの件数","overlaps":"分割の組ごとの重なりの数","errors":"阻害する誤り（最大 20 件）"},
#  "エラー":"train と test が無い・読めない時は ValueError（INVALID_INPUT）"}
def split_check(req):
    paths = {name: req.get(name) for name in SPLITS}
    if not paths["train"] or not paths["test"]:
        raise ValueError("train と test のパスが必要です")
    sets, counts = {}, {}
    for name in SPLITS:
        if paths[name] is None:
            continue
        sets[name], counts[name] = read_set(paths[name])
    overlaps, errors = {}, []
    for a, b in itertools.combinations([s for s in SPLITS if s in sets], 2):
        n = len(sets[a] & sets[b])
        overlaps[f"{a}/{b}"] = n
        if n and ((a, b) in BLOCKING or (b, a) in BLOCKING):
            errors.append(f"{a} と {b} に同じ行が {n} 件あります（評価が学習の結果を先に見ることになります）")
    return {"ok": not errors, "counts": counts, "overlaps": overlaps, "errors": errors[:MAX_ISSUES]}
