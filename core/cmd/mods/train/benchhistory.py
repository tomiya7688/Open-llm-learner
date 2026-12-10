# 評価の履歴（benchmark_history）。benchmark_suite の結果を、モデルのフォルダ内の JSON Lines（1行1件）に追記し、後から読み戻す。
# {"責務":{"benchhistory":"評価の結果を要点だけに絞って bench_history.jsonl へ追記し、末尾の件数だけ読み戻す"},
#  "処理":["結果から要点（合否・困惑度・再現率・データの指紋）を取り出す","モデルのフォルダに1行ずつ追記する","末尾の件数を古い順に読み戻す"],
#  "引数":{"model_dir":"モデルのフォルダ","result":"benchmark_suite の戻り値","label":"履歴の名前（1 から 80 字）","limit":"読み戻す件数（1 から 100）"},
#  "戻り値":{"append_history":"追記した1件の辞書","read_history":"古い順の辞書のリスト"},
#  "副作用":{"ファイル":"append_history は <model_dir>/bench_history.jsonl に追記する。read_history は読み取りのみ"},
#  "エラー":"入力の誤り・壊れた行は trainer.InputError"}
import json
from pathlib import Path

import trainer

# 履歴ファイルの名前（モデルのフォルダ直下）。
HISTORY_NAME = "bench_history.jsonl"
# 名前の最大の字数。
LABEL_MAX = 80
# 読み戻す件数の下限と上限。
LIMIT_MIN = 1
LIMIT_MAX = 100
# 読み戻す件数の既定値。
LIMIT_DEFAULT = 20


def _dig(obj, *keys):
    # {"責務":{"_dig":"入れ子の辞書から値を取り出す。途中が辞書でなければ None を返す"},
    #  "引数":{"obj":"調べる値","keys":"順に辿るキー"},"戻り値":"見つかった値、無ければ None"}
    cur = obj
    for key in keys:
        if not isinstance(cur, dict) or key not in cur:
            return None
        cur = cur[key]
    return cur


def append_history(model_dir, result, label):
    # {"責務":{"append_history":"評価の結果から要点を取り出し、モデルのフォルダの履歴へ1行追記する"},
    #  "処理":["モデルのフォルダが実在するかを検査する","名前の空・字数を検査する","結果に pass があるかを検査する","要点を1件の辞書にして JSON Lines で追記する"],
    #  "引数":{"model_dir":"モデルのフォルダ","result":"benchmark_suite の戻り値（pass・bench・agreement）","label":"履歴の名前"},
    #  "戻り値":"追記した1件の辞書（label・pass・perplexity・reproducible_rate・dataset_sha256）",
    #  "副作用":"<model_dir>/bench_history.jsonl の末尾に1行追記する",
    #  "エラー":"フォルダが無い・名前が不正・pass が無い時は trainer.InputError"}
    folder = Path(model_dir)
    if not folder.is_dir():
        raise trainer.InputError(f"モデルのフォルダが見つかりません: {model_dir}")
    if not isinstance(label, str) or label == "":
        raise trainer.InputError("履歴の名前（label）は空でない文字列で指定してください")
    if len(label) > LABEL_MAX:
        raise trainer.InputError(f"履歴の名前（label）は {LABEL_MAX} 字以内で指定してください")
    if not isinstance(result, dict) or "pass" not in result:
        raise trainer.InputError("評価の結果に pass が無いので、履歴に追記できません")
    # 1件の要点。詳しい値は benchmark_suite の結果そのものを別に保存する。
    record = {
        "label": label,
        "pass": bool(result["pass"]),
        "perplexity": _dig(result, "bench", "perplexity"),
        "reproducible_rate": _dig(result, "agreement", "reproducible_rate"),
        "dataset_sha256": _dig(result, "bench", "dataset_sha256"),
    }
    # 1行の JSON にして末尾へ追記する（非 ASCII はそのまま書く）。
    with open(folder / HISTORY_NAME, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    return record


def read_history(model_dir, limit=LIMIT_DEFAULT):
    # {"責務":{"read_history":"履歴の全行を読み、末尾の limit 件を古い順に返す"},
    #  "処理":["limit の型と範囲を検査する","履歴ファイルが無ければ空のリストを返す","全行を JSON として読み、壊れた行は行番号付きで拒否する","末尾の limit 件を返す"],
    #  "引数":{"model_dir":"モデルのフォルダ","limit":"読み戻す件数（1 から 100 の整数、既定 20）"},
    #  "戻り値":"古い順の辞書のリスト（最大 limit 件）",
    #  "副作用":"読み取りのみ",
    #  "エラー":"limit の誤り・壊れた行（行番号を示す）は trainer.InputError"}
    if isinstance(limit, bool) or not isinstance(limit, int) or not (LIMIT_MIN <= limit <= LIMIT_MAX):
        raise trainer.InputError(f"limit は {LIMIT_MIN} から {LIMIT_MAX} の整数で指定してください")
    path = Path(model_dir) / HISTORY_NAME
    if not path.is_file():
        return []
    records = []
    with open(path, encoding="utf-8") as f:
        for lineno, line in enumerate(f, start=1):
            text = line.strip()
            # 空行は読み飛ばす（追記の途中で改行だけが残った場合など）。
            if text == "":
                continue
            try:
                rec = json.loads(text)
            except json.JSONDecodeError:
                raise trainer.InputError(f"評価の履歴の {lineno} 行目が JSON として読めません")
            if not isinstance(rec, dict):
                raise trainer.InputError(f"評価の履歴の {lineno} 行目がオブジェクトではありません")
            records.append(rec)
    return records[-limit:]
