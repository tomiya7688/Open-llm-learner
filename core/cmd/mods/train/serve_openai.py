# OpenAI 互換の配信口（U715）。GET /v1/models と POST /v1/chat/completions（非ストリーム）を、既存の配信へ足す。
# {"責務":{"module":"配信の成果物を OpenAI の形で一覧し、チャットの要求を既存の生成の仕組みへ渡して OpenAI の形で返す"},
#  "処理":["models は成果物の名前（フォルダ名）を data に並べる","chat/completions は messages を一つの文にし、kind ごとの既存の生成（ngram_generate・trainer.generate・package_run）を呼ぶ"],
#  "引数":{},"戻り値":{},"副作用":{"通信":"応答を書く"},
#  "補足":["認証は serve_main.with_auth が外側で行う（GET /v1/ も POST も同じ表・保存先で照合する）","stream: true は未対応のため 400 で拒否する（設計書 openai-compatible-runtime.md）"]}
import json
import os
import time

import serve_common

MAX_NEW = 512  # 応答の長さの上限（package_run の上限に合わせる）
DEFAULT_NEW = 64


# {"責務":{"model_names":"成果物のフォルダの一覧を、名前（フォルダ名）から引ける辞書にする"},
#  "引数":{"model_dirs":"フォルダの文字列、またはフォルダの一覧"},"戻り値":"名前をキー、フォルダを値とする辞書（一覧の順）","エラー":"なし"}
def model_names(model_dirs):
    if isinstance(model_dirs, str):
        model_dirs = [model_dirs]
    return {os.path.basename(os.path.normpath(d)): d for d in model_dirs}


# {"責務":{"models_doc":"GET /v1/models の応答（OpenAI の list 形式）を作る"},
#  "引数":{"names":"model_names の辞書"},"戻り値":"{object: list, data: [{id, object: model, created, owned_by}]}","エラー":"なし"}
def models_doc(names):
    now = int(time.time())
    return {"object": "list",
            "data": [{"id": n, "object": "model", "created": now, "owned_by": "open-llm-learner"} for n in names]}


# {"責務":{"messages_to_prompt":"messages（role と content の並び）を、生成に渡す一つの文にする"},
#  "処理":["各要素が role・content（文字列）を持つか検査する","content を改行で連ねる"],
#  "引数":{"messages":"JSON を読んだ messages"},"戻り値":"文（空でない文字列）","エラー":"形の誤り・空は ValueError"}
def messages_to_prompt(messages):
    if not isinstance(messages, list) or not messages:
        raise ValueError("messages は空でない配列にしてください")
    parts = []
    for m in messages:
        if not isinstance(m, dict) or not isinstance(m.get("role"), str) or not isinstance(m.get("content"), str):
            raise ValueError("messages の各要素は文字列の role と content を持つ辞書にしてください")
        parts.append(m["content"])
    prompt = "\n".join(parts)
    if not prompt.strip():
        raise ValueError("messages の content が空です")
    return prompt


# {"責務":{"generate_text":"kind ごとの既存の生成の仕組みで、文の続きを作る（新しい生成器は作らない）"},
#  "処理":["ngram は ngram.ngram_generate、neural は trainer.generate、package は package.package_run（kind=text）を呼ぶ"],
#  "引数":{"kind":"ngram・neural・package","model_dir":"成果物のフォルダ","prompt":"文","max_new":"最大の長さ","temperature":"温度（None なら既定）","seed":"種"},
#  "戻り値":{"text":"続きの文字列","tokens":"生成した数（不明なら None）","stopped":"停止語で止まったか"},"エラー":"生成の入力の誤りは ValueError"}
def generate_text(kind, model_dir, prompt, max_new, temperature, seed):
    if kind == "ngram":
        import ngram
        res = ngram.ngram_generate({"model_dir": model_dir, "prompt": prompt, "max_new_tokens": max_new, "seed": seed})
        return {"text": res["text"], "tokens": res["tokens"], "stopped": bool(res["stopped"])}
    if kind == "neural":
        import trainer
        req = {"model_dir": model_dir, "prompt": prompt, "max_new_tokens": max_new, "seed": seed, "device": "cpu"}
        if temperature is not None:
            req["temperature"] = temperature
        res = trainer.generate(req)
        return {"text": res.get("continuation", ""), "tokens": res.get("new_tokens"), "stopped": bool(res.get("stopped"))}
    import package
    req = {"kind": "text", "package_dir": model_dir, "text": prompt, "max_new_tokens": max_new, "seed": seed}
    if temperature is not None:
        req["temperature"] = temperature
    res = package.package_run(req)
    return {"text": res["text"], "tokens": None, "stopped": False}


# {"責務":{"chat_doc":"生成の結果を OpenAI の chat.completion の形にする"},
#  "引数":{"model":"モデル名","prompt":"入力の文","gen":"generate_text の結果"},
#  "戻り値":"{id, object: chat.completion, created, model, choices:[{index, message:{role: assistant, content}, finish_reason}], usage}","エラー":"なし"}
def chat_doc(model, prompt, gen):
    prompt_tokens = len(prompt.encode("utf-8"))
    completion = gen["tokens"] if isinstance(gen["tokens"], int) else len(gen["text"].encode("utf-8"))
    return {"id": "chatcmpl-" + os.urandom(6).hex(), "object": "chat.completion", "created": int(time.time()),
            "model": model,
            "choices": [{"index": 0, "message": {"role": "assistant", "content": gen["text"]},
                         "finish_reason": "stop" if gen["stopped"] else "length"}],
            "usage": {"prompt_tokens": prompt_tokens, "completion_tokens": completion,
                      "total_tokens": prompt_tokens + completion}}


# {"責務":{"parse_chat":"POST /v1/chat/completions の本文を検査して、生成の値にする"},
#  "処理":["model は配信の名前（無ければ先頭）から選ぶ","stream が真なら拒否する","max_tokens・temperature・seed の型と範囲を確かめる"],
#  "引数":{"body":"JSON を読んだ本文","names":"model_names の辞書"},
#  "戻り値":"(モデル名, フォルダ, prompt, max_new, temperature, seed)","エラー":"形の誤りは ValueError、未知の model は LookupError"}
def parse_chat(body, names):
    if not isinstance(body, dict):
        raise ValueError("本文は JSON の辞書にしてください")
    model = body.get("model", next(iter(names)))
    if not isinstance(model, str) or model not in names:
        raise LookupError("未知の model です: " + str(model)[:80])
    if body.get("stream", False) is not False:
        raise ValueError("stream は未対応です（stream: false で送ってください）")
    prompt = messages_to_prompt(body.get("messages"))
    max_new = body.get("max_tokens", DEFAULT_NEW)
    if not isinstance(max_new, int) or isinstance(max_new, bool) or not 1 <= max_new <= MAX_NEW:
        raise ValueError(f"max_tokens は 1 から {MAX_NEW} の整数にしてください")
    temperature = body.get("temperature")
    if temperature is not None and (isinstance(temperature, bool) or not isinstance(temperature, (int, float)) or temperature < 0):
        raise ValueError("temperature は 0 以上の数にしてください")
    seed = body.get("seed", 0)
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise ValueError("seed は整数にしてください")
    return model, names[model], prompt, max_new, temperature, seed


# {"責務":{"with_openai":"既存の要求処理に、GET /v1/models と POST /v1/chat/completions を足した派生クラスを返す"},
#  "処理":["/v1/models の GET と /v1/chat/completions の POST だけを扱い、他は元の処理へ渡す","生成は serve_common.slot の枠を取れた時だけ行う（取れなければ 429）"],
#  "引数":{"base":"既存の要求処理クラス","kind":"ngram・neural・package","model_dirs":"成果物のフォルダ（一覧も可）"},"戻り値":"派生クラス",
#  "エラー":"本文の誤りは 400、未知の model は 404、生成の失敗は 500、枠なしは 429（OpenAI 形の error）"}
def with_openai(base, kind, model_dirs):
    names = model_names(model_dirs)

    class OpenAIHandler(base):
        # {"責務":{"_oai_json":"JSON の応答を返す"},"引数":{"status":"HTTP の状態","doc":"辞書"},"戻り値":"なし","副作用":{"通信":"応答を書く"}}
        def _oai_json(self, status, doc):
            body = json.dumps(doc, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        # {"責務":{"_oai_error":"OpenAI 形の誤り {error:{message,type}} を返す"},"引数":{"status":"HTTP の状態","message":"理由"},"戻り値":"なし"}
        def _oai_error(self, status, message):
            self._oai_json(status, {"error": {"message": message, "type": "invalid_request_error"}})

        # {"責務":{"do_GET":"GET /v1/models を返し、他は元の do_GET へ渡す"},"引数":{},"戻り値":"なし"}
        def do_GET(self):
            if self.path.split("?", 1)[0] == "/v1/models":
                return self._oai_json(200, models_doc(names))
            return super().do_GET()

        # {"責務":{"do_POST":"POST /v1/chat/completions を処理し、他は元の do_POST へ渡す"},"引数":{},"戻り値":"なし","エラー":"400・404・429・500"}
        def do_POST(self):
            if self.path.split("?", 1)[0] != "/v1/chat/completions":
                return super().do_POST()
            ok, length = serve_common.length_ok(self.headers.get("Content-Length", "0"))
            if not ok:
                return self._oai_error(400, "Content-Length が不正です")
            try:
                body = json.loads(self.rfile.read(length).decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                return self._oai_error(400, "JSON の本文が不正です")
            try:
                model, folder, prompt, max_new, temperature, seed = parse_chat(body, names)
            except LookupError as exc:
                return self._oai_error(404, str(exc))
            except ValueError as exc:
                return self._oai_error(400, str(exc))
            with serve_common.slot() as got:
                if not got:
                    return self._oai_error(429, "別の要求を処理中です。あとで送ってください")
                try:
                    gen = generate_text(kind, folder, prompt, max_new, temperature, seed)
                except ValueError as exc:
                    return self._oai_error(400, str(exc))
                except Exception as exc:  # noqa: BLE001 生成の予期しない失敗は 500 で返す
                    return self._oai_error(500, "生成に失敗しました: " + str(exc)[:200])
            self._oai_json(200, chat_doc(model, prompt, gen))

    return OpenAIHandler
