# 合成処理（規則→検索→ranker→テンプレート）を一つの spec で順に実行する。
# {"責務":{"module":"stages の並びを順に実行し、各段の出力を次の段へ渡して最後の結果を返す"},
#  "処理":["spec と query を検める","段の順序を実行前に検める","規則・検索・順位付け・テンプレートの段を順に実行する"],
#  "補足":"成果物 pipeline.json の保存と読込み（U655）を含む。pipeline.py（op の連鎖実行）とは別の役割。"}
import json
import os
import shutil

import bm25
import ranker
import retrieval_stage
import rule_recipe

KINDS = ("rule", "bm25", "ranker", "template")
MAX_STAGES = 16
MAX_QUERY_CHARS = 1000
FORMAT_VERSION = 1
PIPELINE_FILE = "pipeline.json"
# 部品のフォルダを指す設定キー（kind ごと）
PARTS_DIR = "parts"
PART_KEYS = {"rule": "model_dir", "bm25": "index_dir", "ranker": "model_dir"}


# {"責務":{"_check_stages":"spec の stages を検め、段の順序（ranker は候補を作る bm25 の後）を確かめる"},
#  "引数":{"spec":"stages を持つ辞書"},
#  "戻り値":"段の一覧",
#  "エラー":"stages が空・多すぎる・未知の kind・順序が不正なら ValueError"}
def _check_stages(spec):
    stages = spec.get("stages") if isinstance(spec, dict) else None
    if not isinstance(stages, list) or not stages:
        raise ValueError("stages は 1 件以上の配列にしてください")
    if len(stages) > MAX_STAGES:
        raise ValueError("stages は 16 件以内にしてください")
    have_candidates = False
    for i, st in enumerate(stages):
        if not isinstance(st, dict) or st.get("kind") not in KINDS:
            raise ValueError("stages[%d] の kind は rule・bm25・ranker・template のいずれかにしてください" % i)
        kind = st["kind"]
        if kind == "bm25":
            # 検索段の方式は search_kind で選ぶ（無ければ bm25、未知は ValueError）
            retrieval_stage.resolve_kind({"kind": st.get("search_kind", "bm25")})
            have_candidates = True
        elif kind == "ranker" and not have_candidates:
            raise ValueError("stages[%d] の ranker の前に候補を作る bm25 段が必要です" % i)
        elif kind == "template" and not isinstance(st.get("template"), str):
            raise ValueError("stages[%d] の template は文字列にしてください" % i)
    return stages


# {"責務":{"_check_spec":"spec と query を検める"},
#  "引数":{"spec":"stages を持つ辞書","query":"問い"},
#  "戻り値":"段の一覧",
#  "エラー":"query が空・長すぎる、または _check_stages の拒否で ValueError"}
def _check_spec(spec, query):
    if not isinstance(query, str) or not query.strip():
        raise ValueError("query を入れてください")
    if len(query) > MAX_QUERY_CHARS:
        raise ValueError("query は 1000 文字以内にしてください")
    return _check_stages(spec)


# {"責務":{"_check_artifact_spec":"保存・読込み用に spec を検め、循環参照と存在しない部品の参照を拒否する"},
#  "処理":["_check_stages で形を検める","段の ref が自分自身（番号または id）を指す循環を拒否する","rule・bm25・ranker が参照するフォルダの存在を確かめる"],
#  "引数":{"spec":"stages を持つ辞書"},
#  "戻り値":"段の一覧",
#  "エラー":"形の誤り・循環・部品フォルダが無い場合は ValueError"}
def _check_artifact_spec(spec):
    stages = _check_stages(spec)
    for i, st in enumerate(stages):
        ref = st.get("ref")
        if ref is not None and (ref == i or (isinstance(ref, str) and ref == st.get("id"))):
            raise ValueError("stages[%d] の ref が自分自身を指しています（循環）" % i)
        key = PART_KEYS.get(st["kind"])
        if key is not None and st.get(key) not in (None, ""):
            path = st[key]
            if not isinstance(path, str) or not os.path.isdir(path):
                raise ValueError("stages[%d] の %s が指すフォルダがありません" % (i, key))
    return stages


# {"責務":{"run_composite":"段を順に実行する。規則が一致して reply があれば、そこで止めて返す"},
#  "処理":["spec を検める","rule は model_dir の規則で query を照合し、一致かつ reply があれば停止","bm25 は候補を作り、ranker は候補を並べ替える","template は {query}・{top}・{count} を置換して text にする"],
#  "引数":{"spec":"stages（kind と各段の設定）を持つ辞書","query":"問い"},
#  "戻り値":{"text":"最後の文字列（無ければ先頭候補）","candidates":"候補の文字列の配列","stopped_at":"規則で止めた段の番号（止めなければ null）"},
#  "エラー":"spec・query の誤り、各段の成果物の誤りは ValueError"}
def run_composite(spec, query):
    stages = _check_spec(spec, query)
    candidates = []
    text = None
    for i, st in enumerate(stages):
        kind = st["kind"]
        if kind == "rule":
            out = rule_recipe.rule_run({"model_dir": st.get("model_dir", ""), "input": query})
            if out.get("matched") and isinstance(st.get("reply"), str):
                # 規則が一致したので、後の段は実行せず返す
                return {"text": st["reply"], "candidates": candidates, "stopped_at": i}
        elif kind == "bm25":
            if retrieval_stage.resolve_kind({"kind": st.get("search_kind", "bm25")}) == "embed":
                # embed の候補は文書 id（文字列）になる
                res = retrieval_stage.search_stage("embed", st.get("index_dir", ""), query,
                                                   st.get("k", 5))["results"]
                candidates = [r["id"] for r in res]
            else:
                res = bm25.bm25_search({"model_dir": st.get("index_dir", ""), "query": query,
                                        "top_k": st.get("k", 5)})["results"]
                candidates = [r["text"] for r in res]
        elif kind == "ranker":
            if candidates:
                out = ranker.ranker_rank({"model_dir": st.get("model_dir", ""), "query": query,
                                          "candidates": candidates})
                candidates = [r["text"] for r in out["ranked"]]
        else:
            text = (st["template"].replace("{query}", query)
                    .replace("{top}", candidates[0] if candidates else "")
                    .replace("{count}", str(len(candidates))))
    if text is None and candidates:
        text = candidates[0]
    return {"text": text, "candidates": candidates, "stopped_at": None}


# {"責務":{"_bundle_parts":"spec の部品フォルダを model_dir/parts/ へコピーし、パスを model_dir からの相対パスにした新しい spec を返す"},
#  "引数":{"model_dir":"保存先フォルダ","spec":"検めた spec"},
#  "戻り値":"相対パスにした spec の写し（元の spec は変えない）",
#  "副作用":"model_dir/parts/<段番号>_<kind> にフォルダを複製する（既にあれば作り直す）"}
def _bundle_parts(model_dir, spec):
    out = json.loads(json.dumps(spec))
    for i, st in enumerate(out["stages"]):
        key = PART_KEYS.get(st["kind"])
        if key is None or st.get(key) in (None, ""):
            continue
        rel = "%s/%d_%s" % (PARTS_DIR, i, st["kind"])
        dest = os.path.join(model_dir, PARTS_DIR, "%d_%s" % (i, st["kind"]))
        if os.path.isdir(dest):
            shutil.rmtree(dest)
        shutil.copytree(st[key], dest)
        st[key] = rel
    return out


# {"責務":{"_resolve_parts":"読込んだ spec の部品パスを解く。相対パスは model_dir 基準の絶対パスにし、絶対パス（同梱前の成果物）はそのまま通す"},
#  "引数":{"model_dir":"成果物のフォルダ","spec":"pipeline.json の spec"},
#  "戻り値":"パスを解いた spec",
#  "エラー":"相対パスが .. を含む、または解いた先が model_dir の外なら ValueError"}
def _resolve_parts(model_dir, spec):
    stages = spec.get("stages") if isinstance(spec, dict) else None
    if not isinstance(stages, list):
        return spec
    root = os.path.realpath(model_dir)
    for i, st in enumerate(stages):
        key = PART_KEYS.get(st.get("kind")) if isinstance(st, dict) else None
        path = st.get(key) if key else None
        if not isinstance(path, str) or path == "" or os.path.isabs(path):
            continue
        if ".." in path.replace("\\", "/").split("/"):
            raise ValueError("stages[%d] の %s に .. は使えません" % (i, key))
        full = os.path.realpath(os.path.join(model_dir, path))
        if full != root and not full.startswith(root + os.sep):
            raise ValueError("stages[%d] の %s が成果物の外を指しています" % (i, key))
        st[key] = full
    return spec


# {"責務":{"save_composite":"spec を検めて model_dir/pipeline.json に版つきで保存する"},
#  "処理":["_check_artifact_spec で検める","model_dir を作り、部品フォルダを parts/ へ同梱して相対パスに直す","format_version と spec を JSON で書く"],
#  "引数":{"model_dir":"保存先フォルダ","spec":"stages を持つ辞書"},
#  "戻り値":"書いた pipeline.json のパス",
#  "エラー":"spec の誤り・model_dir が文字列でない場合は ValueError"}
def save_composite(model_dir, spec):
    if not isinstance(model_dir, str) or not model_dir:
        raise ValueError("model_dir を入れてください")
    _check_artifact_spec(spec)
    os.makedirs(model_dir, exist_ok=True)
    bundled = _bundle_parts(model_dir, spec)
    path = os.path.join(model_dir, PIPELINE_FILE)
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"format_version": FORMAT_VERSION, "spec": bundled}, f, ensure_ascii=False, indent=2)
    return path


# {"責務":{"load_composite":"model_dir/pipeline.json を読み、検めて spec を返す"},
#  "引数":{"model_dir":"成果物のフォルダ"},
#  "戻り値":"spec（stages を持つ辞書）",
#  "エラー":"pipeline.json が無い・JSON が壊れている・版が違う・spec の誤り（空の段・循環・部品が無い）は ValueError"}
def load_composite(model_dir):
    path = os.path.join(model_dir if isinstance(model_dir, str) else "", PIPELINE_FILE)
    if not os.path.isfile(path):
        raise ValueError("pipeline.json がありません")
    try:
        with open(path, encoding="utf-8") as f:
            doc = json.load(f)
    except (ValueError, OSError):
        raise ValueError("pipeline.json を読めません（JSON が壊れています）")
    if not isinstance(doc, dict) or doc.get("format_version") != FORMAT_VERSION:
        raise ValueError("pipeline.json の format_version が違います")
    spec = _resolve_parts(model_dir, doc.get("spec"))
    _check_artifact_spec(spec)
    return spec


# {"責務":{"composite_run":"op 入口。req の spec（または model_dir から読んだ spec）と query で run_composite を呼ぶ"},
#  "引数":{"req":"query と、spec か model_dir を持つ辞書"},
#  "戻り値":"run_composite の結果",
#  "エラー":"spec と model_dir の両方が無い場合、および run_composite・load_composite と同じ（ValueError）"}
def composite_run(req):
    spec = req.get("spec")
    if spec is None:
        if not req.get("model_dir"):
            raise ValueError("spec か model_dir を入れてください")
        spec = load_composite(req["model_dir"])
    return run_composite(spec, req.get("query"))
