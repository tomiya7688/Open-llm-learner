# Strata（導入済みの言語モデル Runtime）で判断ラベルを決める。Strata は文章で答え、その答えを候補のラベルに照らす。
# {"責務":{"_timeout_option":"接続の待ち時間（秒）を読み、正の有限な数だけ許す（U371）"},
#  "引数":{"req":"入力（辞書）。timeout が無い時は 30 秒"},
#  "戻り値":{"timeout":"正の有限な数（float）"},"エラー":{"ValueError":"0 以下・無限大・NaN の時"},"副作用":{}}
def _timeout_option(req):
    timeout = float(req.get("timeout", 30))
    if not (timeout > 0 and math.isfinite(timeout)):
        raise ValueError("timeout は正の有限な秒数にしてください")
    return timeout


import math
import os
import re
import sys
import time

# tools/strata_adapter の導入機の部品（StrataClient）を使う。リポジトリの場所から相対に見つける
_ADAPTER = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "tools", "strata_adapter"))
if _ADAPTER not in sys.path:
    sys.path.insert(0, _ADAPTER)

MAX_LABELS = 50
MAX_TEXT = 4000


# {"責務":{"build_messages":"候補のラベルと文から、Strata に渡す chat の messages を作る"},
#  "引数":{"text":"判断する文","labels":"候補のラベル（重複なし・2〜50 件）"},
#  "戻り値":{"messages":"system と user の二つの message"},"エラー":"候補や文の形が違う時は ValueError"}
def build_messages(text, labels):
    if not isinstance(labels, list) or not (2 <= len(labels) <= MAX_LABELS) or not all(isinstance(x, str) and x for x in labels):
        raise ValueError(f"labels は 2〜{MAX_LABELS} 件の空でない文字列の配列にしてください")
    if len(set(labels)) != len(labels):
        raise ValueError("labels に同じラベルがあります")
    if not isinstance(text, str) or not text or len(text) > MAX_TEXT:
        raise ValueError(f"text は 1〜{MAX_TEXT} 文字の文字列にしてください")
    system = "次の文を、候補のラベルのうち一つだけで分類してください。答えはラベルの文字だけを書き、ほかの言葉は書かないでください。候補: " + ", ".join(labels)
    return [{"role": "system", "content": system}, {"role": "user", "content": text}]


# {"責務":{"pick_label":"Strata の答えを候補と照らし、一つのラベルに決める（前後の空白や句読点は取り除いて比べる）"},
#  "引数":{"reply":"Strata の答え","labels":"候補のラベル"},"戻り値":{"label":"候補のラベル"},
#  "エラー":"答えが候補に一つも一致しない・二つ以上一致する時は ValueError"}
def pick_label(reply, labels):
    cleaned = re.sub(r"[\s。．.、,!！?？\"'「」]+", "", reply or "").lower()
    hits = [lab for lab in labels if re.sub(r"[\s。．.、,!！?？\"'「」]+", "", lab).lower() == cleaned]
    if len(hits) != 1:
        raise ValueError("Strata の答えが候補のラベルに一つだけ一致しませんでした")
    return hits[0]


# {"責務":{"StrataNoReply":"Strata に接続できない・応答を得られなかった時の例外（ValueError の一種。答えの誤りとは区別する）"}}
class StrataNoReply(ValueError):
    pass


# {"責務":{"_ask":"Strata に指示文を送り、答えと応答にかかった秒数を測る（応答を得られなければ未測定として StrataNoReply）"},
#  "処理":["入力を検査して messages を作る","timeout を検査する","client が無ければ導入機の StrataClient を作る","perf_counter で chat の前後を測る（健康確認と入力のトークン数の確認を含む）","接続・応答の失敗は StrataNoReply にする"],
#  "引数":{"req":"text・labels・base_url（既定は導入機と同じ）・timeout（秒）","client":"chat を持つ相手（試験用。省略可）"},
#  "戻り値":{"reply":"Strata の答え","seconds":"chat にかかった秒数（小数第 3 位まで・float）"},
#  "副作用":{"ネットワーク":"Strata（127.0.0.1 などの接続先）へ問い合わせる"},
#  "エラー":{"ValueError":"入力の誤り","StrataNoReply":"接続できない・応答を得られない（未測定）"}}
def _ask(req, client=None):
    messages = build_messages(req.get("text"), req.get("labels"))
    timeout = _timeout_option(req)
    if client is None:
        import strata_client
        base_url = req.get("base_url", strata_client.DEFAULT_BASE_URL)
        client = strata_client.StrataClient(base_url=base_url, timeout=timeout)
    started = time.perf_counter()
    try:
        reply = client.chat(messages, max_tokens=16)
    except Exception as e:  # 接続・応答の失敗は入力側の誤りとして返す（Strata の例外の種類に依存しない）
        raise StrataNoReply(f"Strata に問い合わせできませんでした: {e}") from e
    seconds = round(time.perf_counter() - started, 3)
    return {"reply": reply, "seconds": seconds}


# {"責務":{"strata_judge":"候補のラベルの中から一つを Strata に選ばせ、答えが候補に一致した時だけラベルとして返す（応答の秒数も返す）"},
#  "処理":["_ask で答えと秒数を得る（接続の失敗は StrataNoReply）","答えを候補と照らし、一致しなければ拒否する"],
#  "引数":{"req":"text・labels・base_url（既定は導入機と同じ）・timeout（秒）","client":"試験用（省略可）"},
#  "戻り値":{"label":"選ばれたラベル","reply":"Strata の答え","seconds":"応答にかかった秒数（float）"},
#  "エラー":"Strata の接続・応答の失敗は StrataNoReply（ValueError の一種）。答えの誤りは ValueError"}
def strata_judge(req, client=None):
    res = _ask(req, client=client)
    return {"label": pick_label(res["reply"], req["labels"]), "reply": res["reply"], "seconds": res["seconds"]}


# {"責務":{"strata_judge_timed":"strata_judge と同じ判断を、未測定を含めて必ず辞書で返す（接続できない時は seconds を None にし、成功扱いにしない）"},
#  "処理":["_ask を呼ぶ。接続の失敗は measured を false・seconds を None・label を None にして返す","答えの照合が失敗したら、測った秒数は残し label を None にする","成功なら measured を true にする"],
#  "引数":{"req":"strata_judge と同じ","client":"試験用（省略可）"},
#  "戻り値":{"label":"選ばれたラベルまたは None","reply":"答えまたは None","seconds":"測った秒数または None（未測定）","measured":"秒数を測れたか","error":"失敗の説明または None"},
#  "エラー":"入力の誤り（labels・text・timeout の形）は ValueError のまま送出する"}
def strata_judge_timed(req, client=None):
    try:
        res = _ask(req, client=client)
    except StrataNoReply as e:
        return {"label": None, "reply": None, "seconds": None, "measured": False, "error": str(e)}
    try:
        label, error = pick_label(res["reply"], req["labels"]), None
    except ValueError as e:
        label, error = None, str(e)
    return {"label": label, "reply": res["reply"], "seconds": res["seconds"], "measured": True, "error": error}


# {"責務":{"strata_evaluate":"ラベル付きデータ（ラベル<TAB>文）で、Strata の判断の正解率を返す。候補に無い答えは誤答として数える（op: strata_evaluate）"},
#  "処理":["データの行を読み、ラベルの一覧を候補にする","各文を strata_judge と同じ規則で判断する","答えが候補に一致しない行は誤答として数え、件数を返す"],
#  "引数":{"req":"dataset（ラベル<TAB>文）・base_url・timeout"},
#  "戻り値":{"accuracy":"正解率","rows":"行数","unparsed":"候補に一致しなかった答えの件数"},
#  "エラー":"データの誤り・接続の失敗は ValueError（接続が失敗した行は評価を止める）"}
def strata_evaluate(req, client=None):
    path = req.get("dataset")
    if not isinstance(path, str) or not os.path.isfile(path):
        raise ValueError("dataset は存在するファイルのパスにしてください")
    rows = []
    with open(path, encoding="utf-8") as f:
        for raw in f:
            line = raw.rstrip("\n")
            if not line.strip():
                continue
            parts = line.split("\t", 1)
            if len(parts) != 2 or not parts[0] or not parts[1].strip():
                raise ValueError("各行はラベル<TAB>文の形にしてください")
            rows.append((parts[0], parts[1]))
    if not rows:
        raise ValueError("評価する行がありません")
    labels = sorted({lab for lab, _ in rows})
    if len(labels) < 2 or len(labels) > MAX_LABELS:
        raise ValueError(f"ラベルは 2〜{MAX_LABELS} 種類にしてください")
    correct, unparsed = 0, 0
    for truth, text in rows:
        try:
            pred = strata_judge({"text": text, "labels": labels, "base_url": req.get("base_url"),
                                 "timeout": req.get("timeout", 30)}, client=client)["label"]
        except ValueError as e:
            # 候補に無い答え（pick_label の拒否）は誤答として数える。接続の失敗は評価全体を止める
            if "一致しませんでした" not in str(e):
                raise
            unparsed += 1
            continue
        if pred == truth:
            correct += 1
    return {"accuracy": correct / len(rows), "rows": len(rows), "unparsed": unparsed}
