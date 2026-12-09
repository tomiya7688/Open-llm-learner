# Strata（導入済みの言語モデル Runtime）で判断ラベルを決める。Strata は文章で答え、その答えを候補のラベルに照らす。
# {"責務":{"strata_judge":"候補のラベルの中から一つを Strata に選ばせ、答えが候補に一致した時だけラベルとして返す"},
#  "処理":["候補のラベルと文を指示文にまとめる","Strata の chat で答えを得る","答えを候補と照らし、一致しなければ拒否する"],
#  "引数":[],"戻り値":[],"副作用":{"ネットワーク":"Strata（127.0.0.1 などの接続先）へ問い合わせる"}}
import os
import re
import sys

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


# {"責務":{"strata_judge":"Strata に候補から一つを選ばせ、そのラベルを返す（op: strata_judge）"},
#  "処理":["入力を検査して messages を作る","StrataClient.chat で答えを得る","pick_label で候補に照らす"],
#  "引数":{"req":"text・labels・base_url（既定は導入機と同じ）・timeout（秒）"},
#  "戻り値":{"label":"選ばれたラベル","reply":"Strata の答え"},
#  "エラー":"Strata の接続・応答・答えの誤りは ValueError"}
def strata_judge(req, client=None):
    messages = build_messages(req.get("text"), req.get("labels"))
    if client is None:
        import strata_client
        base_url = req.get("base_url", strata_client.DEFAULT_BASE_URL)
        client = strata_client.StrataClient(base_url=base_url, timeout=float(req.get("timeout", 30)))
    try:
        reply = client.chat(messages, max_tokens=16)
    except Exception as e:  # 接続・応答の失敗は入力側の誤りとして返す（Strata の例外の種類に依存しない）
        raise ValueError(f"Strata に問い合わせできませんでした: {e}") from e
    return {"label": pick_label(reply, req["labels"]), "reply": reply}
