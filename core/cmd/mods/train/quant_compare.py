# 量子化の方式ごとの大きさと評価の結果を、方式名の順の一覧にする（U1312）。
# {"責務":{"module":"方式の一覧と評価から、方式ごとに一行（方式名・大きさ・評価）の比較一覧を作る。既存の大きさの表と評価を読むだけで、量子化は変えない"},
#  "処理":["方式の一覧と評価の辞書を検査する","方式名の順に並べ、方式ごとに大きさ（既存の表）と評価を一行にする","評価が無い方式は「未評価」と書く"],
#  "補足":["大きさは budget_plan.BYTES_PER_WEIGHT の値（重み 1 個あたりのバイト数）をそのまま使う","評価は quant.json の loss_quant などの数値を渡す想定。新しい計算はしない"],
#  "副作用":{"ファイル":"なし"}}
import budget_plan

NOT_EVALUATED = "未評価"  # 評価が無い方式の表示


# {"責務":{"compare_rows":"方式ごとに一行（方式名・大きさ・評価の結果）の一覧を、方式名の順に返す"},
#  "処理":["方式の一覧が list・tuple か、名前が文字列かを検査する","方式名を昇順に並べる","大きさは sizes から取り、評価は evals から取る（無い・None なら「未評価」）","入力の evals と sizes は変更しない"],
#  "引数":{"methods":"方式名の一覧（空でもよい）","evals":"方式名から評価の値（損失など）への辞書。評価が無い方式は含めなくてよい（省略可）","sizes":"方式名から重み 1 個あたりのバイト数への辞書（省略時は budget_plan.BYTES_PER_WEIGHT）"},
#  "戻り値":{"rows":"方式ごとの辞書の一覧。各要素は {\"方式\": 名前, \"大きさ\": バイト数, \"評価\": 評価の値 または \"未評価\"}"},
#  "副作用":{"ファイル":"なし"},
#  "エラー":"方式の一覧が list・tuple でない、名前が文字列でない、大きさの表に無い方式がある時は ValueError"}
def compare_rows(methods, evals=None, sizes=None):
    if not isinstance(methods, (list, tuple)):
        raise ValueError("方式の一覧は list か tuple にしてください")
    if sizes is None:
        sizes = budget_plan.BYTES_PER_WEIGHT  # 既存の大きさの表をそのまま使う
    if evals is None:
        evals = {}
    rows = []
    # 方式名の順に並べるため、先に検査してから昇順にする
    for name in methods:
        if not isinstance(name, str):
            raise ValueError("方式名は文字列にしてください")
        if name not in sizes:
            raise ValueError(f"方式 {name} の大きさが分かりません")
    for name in sorted(methods):
        value = evals.get(name)
        # 評価が無い（キーが無い・None）時は「未評価」と示す。0 などの値はそのまま表示する
        rows.append({"方式": name, "大きさ": sizes[name], "評価": NOT_EVALUATED if value is None else value})
    return rows
