"""小型モデル向けの共通ベンチマークの集計ロジック（純粋関数・I/Oなし）。

評価結果のレコードを検証し、タスクと指標ごとに平均・件数・最良値を求め、
Markdown の表に整形します。モデルの実行や外部データセットの取得は行いません。
"""

import math

# 指標名と「良い方向」の対応。"higher" は大きいほど良く、"lower" は小さいほど良い。
METRICS = {"accuracy": "higher", "perplexity": "lower", "bleu": "higher"}

# 表の列見出し（順序は to_markdown_table の出力と一致させる）。
_HEADERS = ["タスク", "指標", "平均", "件数", "最良"]


# {"責務":"評価レコードを検証し、正規化したコピーを返す","処理":["dict であることを確認する","task・metric・value を検査する","value を float に変換して返す"],"引数":{"r":"検証する評価レコード（dict）"},"戻り値":"task・metric・value を持つ正規化された dict","エラー":"r が dict でない場合は TypeError、項目が不正な場合は ValueError"}
def validate_record(r):
    # dict 以外は構造自体が不正なので TypeError にする
    if not isinstance(r, dict):
        raise TypeError("評価レコードは dict である必要があります")

    # task は空でない文字列のみ許可する（前後の空白は除去する）
    task = r.get("task")
    if not isinstance(task, str) or not task.strip():
        raise ValueError("task は空でない文字列である必要があります")

    # metric は既知の指標名のみ許可する（非文字列は辞書の検索前に弾く）
    metric = r.get("metric")
    if not isinstance(metric, str) or metric not in METRICS:
        raise ValueError(f"metric は {sorted(METRICS)} のいずれかである必要があります")

    # value は bool を除いた有限の数値のみ許可する（bool は int の下位型なので明示的に除外）
    value = r.get("value")
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("value は数値である必要があります（bool は不可）")
    if not math.isfinite(value):
        raise ValueError("value は有限の数値である必要があります")

    return {"task": task.strip(), "metric": metric, "value": float(value)}


# {"責務":"評価レコードの一覧をタスクと指標ごとに集計する","処理":["空リストを ValueError にする","各レコードを validate_record で検証する","タスク・指標ごとに値を集める","平均・件数・最良値（指標の向きに従う）を計算する"],"引数":{"records":"validate_record を満たすレコードのリスト"},"戻り値":"{task: {metric: {\"mean\": float, \"n\": int, \"best\": float}}} の dict","エラー":"records が空の場合は ValueError、各レコードが不正な場合は TypeError または ValueError"}
def summarize(records):
    # 空の集計は意味を持たないため拒否する
    if not records:
        raise ValueError("records が空です。少なくとも1件の評価レコードが必要です")

    # タスク → 指標 → 値のリスト に振り分ける
    grouped = {}
    for raw in records:
        rec = validate_record(raw)
        grouped.setdefault(rec["task"], {}).setdefault(rec["metric"], []).append(rec["value"])

    # 指標の向きに従って最良値を決め、平均と件数を添える
    summary = {}
    for task, by_metric in grouped.items():
        summary[task] = {}
        for metric, values in by_metric.items():
            best = max(values) if METRICS[metric] == "higher" else min(values)
            summary[task][metric] = {
                "mean": sum(values) / len(values),
                "n": len(values),
                "best": best,
            }
    return summary


# {"責務":"2つの値のうち、指標の向きに照らして a が b より良いかを判定する","処理":["指標名が既知か確認する","向きが higher なら a > b、lower なら a < b を返す"],"引数":{"metric":"指標名（METRICS のキー）","a":"比較する値","b":"比較される値"},"戻り値":"a が厳密に良い場合 True、それ以外は False","エラー":"metric が未知の場合は ValueError"}
def better(metric, a, b):
    # 未知の指標は向きが決まらないため拒否する
    if not isinstance(metric, str) or metric not in METRICS:
        raise ValueError(f"未知の指標です: {metric!r}")

    # 向きに応じて厳密な大小関係を返す（同値は False）
    if METRICS[metric] == "higher":
        return a > b
    return a < b


# {"責務":"集計結果を Markdown の表に整形する","処理":["見出し行と区切り行を作る","タスク名・指標名の昇順に行を並べる","数値を小数点以下4桁に丸めて文字列にする","タスク名中の | を \\| にエスケープする"],"引数":{"summary":"summarize が返す集計結果の dict"},"戻り値":"列 タスク・指標・平均・件数・最良 を持つ Markdown 表の文字列","エラー":"なし（空の summary は見出しだけの表になる）"}
def to_markdown_table(summary):
    # 見出しと区切り行を先に並べる
    lines = [
        "| " + " | ".join(_HEADERS) + " |",
        "|" + "|".join(["---"] * len(_HEADERS)) + "|",
    ]

    # タスク名・指標名の順に決定的な出力にする
    for task in sorted(summary):
        for metric in sorted(summary[task]):
            stats = summary[task][metric]
            cells = [
                str(task).replace("|", "\\|"),
                str(metric),
                f"{stats['mean']:.4f}",
                str(stats["n"]),
                f"{stats['best']:.4f}",
            ]
            lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"
