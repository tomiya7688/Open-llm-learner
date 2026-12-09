# OpenAI 互換ローカルランタイムの生成を、学習MODの op として読む（openai_compat_generate）。
# {"責務":{"module":"ループバックの OpenAI 互換サーバーに一文を送り、本文を返す op を作る"},
#  "処理":["要求の base_url・model・prompt・max_tokens・seed を openai_client に渡す","応答の本文を result として返す"],
#  "引数":{"req":"base_url・model・prompt・max_tokens・seed"},
#  "戻り値":{"text":"本文","tokens_requested":"要求した上限"},"副作用":{"通信":"ループバックへの HTTP のみ"},
#  "エラー":"接続先の誤り・形の誤りは ValueError（INVALID_INPUT）、接続できない場合は ValueError"}
import openai_client


# {"責務":{"openai_compat_generate":"ループバックの OpenAI 互換サーバーで文を生成する（op: openai_compat_generate）"},
#  "引数":{"req":"base_url・model・prompt・max_tokens（既定 64）・seed（既定 0）"},
#  "戻り値":{"text":"本文","tokens_requested":"要求した上限"},"副作用":{"通信":"ループバックのみ"},
#  "エラー":"入力の誤り・接続の失敗は ValueError"}
def openai_compat_generate(req):
    base_url = req.get("base_url")
    max_tokens = req.get("max_tokens", 64)
    seed = req.get("seed", 0)
    try:
        client = openai_client.ChatClient(base_url)
        text = client.chat(req.get("model"), req.get("prompt"), max_tokens, seed)
    except (openai_client.RuntimeUnavailable, openai_client.RuntimeFault) as exc:
        raise ValueError(str(exc)) from exc
    return {"text": text, "tokens_requested": max_tokens}
