# OpenAI 互換ローカルランタイムの生成を、学習MODの op として読む（openai_compat_generate）。
# {"責務":{"module":"ループバックの OpenAI 互換サーバーに一文を送り、本文を返す op を作る"},
#  "処理":["要求の base_url・model・prompt・max_tokens・seed を openai_client に渡す","応答の本文を result として返す"],
#  "引数":{"req":"base_url・model・prompt・max_tokens・seed"},
#  "戻り値":{"text":"本文","tokens_requested":"要求した上限"},"副作用":{"通信":"ループバックへの HTTP のみ"},
#  "エラー":"接続先の誤り・形の誤りは ValueError（INVALID_INPUT）、接続できない場合は ValueError"}
import openai_client


# {"責務":{"openai_compat_generate":"ループバックの OpenAI 互換サーバーで文を生成する（op: openai_compat_generate）"},
#  "処理":["stream の型を検査する（真偽値）","chat_full で本文・終了の理由・usage を得る（停止語は本文から除く）"],
#  "引数":{"req":"base_url・model・prompt・max_tokens（既定 64）・seed（既定 0）・stop（停止語の配列・省略時は既定）・stream（既定 false）"},
#  "戻り値":{"text":"本文","tokens_requested":"要求した上限","finish_reason":"stop・length など、途中で切れた時は incomplete",
#           "usage":"prompt_tokens と completion_tokens（取れなければ None）"},
#  "副作用":{"通信":"ループバックのみ"},
#  "エラー":"入力の誤り・接続の失敗は ValueError"}
def openai_compat_generate(req):
    base_url = req.get("base_url")
    max_tokens = req.get("max_tokens", 64)
    seed = req.get("seed", 0)
    stream = req.get("stream", False)
    if not isinstance(stream, bool):
        raise ValueError("stream は真偽値にしてください")
    try:
        client = openai_client.ChatClient(base_url)
        got = client.chat_full(req.get("model"), req.get("prompt"), max_tokens, seed,
                               stop=req.get("stop"), stream=stream)
    except (openai_client.RuntimeUnavailable, openai_client.RuntimeFault) as exc:
        raise ValueError(str(exc)) from exc
    return {"text": got["text"], "tokens_requested": max_tokens,
            "finish_reason": got["finish_reason"], "usage": got["usage"]}


# {"責務":{"openai_compat_check":"ループバックのランタイムに、期待する本文を持つ文を送り、一致と不一致を数える（op: openai_compat_check）"},
#  "処理":["cases の形を検査する（最大 50 件）","各 case を openai_compat_generate と同じ規則で送る","本文が expect と完全に一致したかを数える"],
#  "引数":{"req":"base_url・model・cases（prompt と expect の組の配列）・seed"},
#  "戻り値":{"passed":"一致した件数","total":"件数","failed":"不一致の番号（先頭 20 件）"},
#  "副作用":{"通信":"ループバックへの HTTP のみ"},"エラー":"形の誤りや接続の失敗は ValueError（INVALID_INPUT）"}
MAX_CASES = 50
MAX_FAILED = 20


def openai_compat_check(req):
    cases = req.get("cases")
    if not isinstance(cases, list) or not cases or len(cases) > MAX_CASES:
        raise ValueError(f"cases は 1 から {MAX_CASES} 件の配列にしてください")
    for c in cases:
        if not isinstance(c, dict) or not isinstance(c.get("prompt"), str) or not c["prompt"]:
            raise ValueError("各 case は空でない prompt を持つ辞書にしてください")
        if not isinstance(c.get("expect"), str):
            raise ValueError("各 case は文字列の expect を持つ必要があります")
    passed, failed = 0, []
    for n, c in enumerate(cases):
        got = openai_compat_generate({"base_url": req.get("base_url"), "model": req.get("model"),
                                      "prompt": c["prompt"], "max_tokens": c.get("max_tokens", 64),
                                      "seed": req.get("seed", 0), "stop": req.get("stop")})["text"]
        if got == c["expect"]:
            passed += 1
        elif len(failed) < MAX_FAILED:
            failed.append(n)
    return {"passed": passed, "total": len(cases), "failed": failed}


# {"責務":{"openai_compat_eval":"OpenAI 互換ランタイムを、期待する本文の完全一致で評価し、比較表の一行にする（op: openai_compat_eval・U199）"},
#  "処理":["openai_compat_check で一致の件数を数える","label（既定は model）と kind（external）を付けて一行にする"],
#  "引数":{"req":"base_url・model・cases・seed・label（省略可）"},
#  "戻り値":{"label":"比較表の名前","kind":"external","passed":"一致の件数","total":"件数"},
#  "副作用":{"通信":"ループバックへの HTTP のみ"},"エラー":"入力の誤りや接続の失敗は ValueError"}
def openai_compat_eval(req):
    res = openai_compat_check(req)
    label = req.get("label") or req.get("model")
    if not isinstance(label, str) or not label:
        raise ValueError("label か model を空でない文字列にしてください")
    return {"label": label, "kind": "external", "passed": res["passed"], "total": res["total"]}
