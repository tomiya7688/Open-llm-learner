# OpenAI 互換の配信口（U715・U947）。GET /v1/models と POST /v1/chat/completions（非ストリームと SSE のストリーム）を、既存の配信へ足す。
# {"責務":{"module":"配信の成果物を OpenAI の形で一覧し、チャットの要求を既存の生成の仕組みへ渡して OpenAI の形で返す"},
#  "処理":["models は成果物の名前（フォルダ名）を data に並べる","chat/completions は messages を一つの文にし、kind ごとの既存の生成（ngram_generate・trainer.generate・package_run）を呼ぶ"],
#  "引数":{},"戻り値":{},"副作用":{"通信":"応答を書く"},
#  "補足":["認証は serve_main.with_auth が外側で行う（GET /v1/ も POST も同じ表・保存先で照合する）","stream: true は SSE で返す（U947・設計書 openai-compatible-runtime.md の 13 節）。生成は完成させてから文字ごとに分けて送る"]}
import json
import os
import time

import chat_context_budget
import chat_tokens
import hf_tokenizer
import markdown_check
import serve_common
from trainer import InputError

MAX_NEW = 512  # 応答の長さの上限（package_run の上限に合わせる）
DEFAULT_NEW = 64
# 文脈の予算（トークン数）。None なら従来どおり全部の発言を送る（既定の挙動を変えないため）
CONTEXT_BUDGET_TOKENS = None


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


# {"責務":{"budget_fields":"GET /v1/models に足す文脈の予算の項目を作る（画面が予算の上限に使う）"},
#  "処理":["context_budget_tokens に予算をそのまま入れる（None なら null）"],
#  "引数":{"budget_tokens":"文脈の予算（トークン）か None（刈り込まない）"},
#  "戻り値":"{context_budget_tokens: 予算か None}（models_doc の項目と並べて足す。既存の項目は変えない）","エラー":"なし",
#  "補足":"OpenAI の形に項目を一つ足すだけなので、標準の受け手は無視できる"}
def budget_fields(budget_tokens):
    # 既存の項目（object・data）は残し、この項目だけを足す
    return {"context_budget_tokens": budget_tokens}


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


# {"責務":{"budget_messages":"チャットの発言の列を、文脈の予算に収まる新しい発言だけにする（D06 の trim_context を配線する）"},
#  "処理":["予算が None なら発言の列をそのまま返す（従来どおり）","messages_to_prompt で形を検査する（誤りは ValueError）","成果物の tokenizer.json を一度だけ読み、各発言のトークン数を数える（読めなければバイト数の概算）","trim_context で残す番号を求め、元の順序のまま発言を選ぶ"],
#  "引数":{"messages":"JSON を読んだ messages（role と content の並び）","budget_tokens":"文脈の予算（1 以上の int）か None","model_dir":"成果物のフォルダ（tokenizer.json を探す。None 可）"},
#  "戻り値":"残した発言の list（予算が None の時は messages そのもの）",
#  "副作用":{"ファイル":"tokenizer.json を読むだけ"},
#  "エラー":"形の誤りは ValueError（messages_to_prompt と同じ）。予算が 1 未満・bool・int でない時も ValueError",
#  "補足":"最新の発言は予算を超えても必ず残る（trim_context の規則）。古い発言から落ちるので、会話の途中は飛ばさない"}
def budget_messages(messages, budget_tokens, model_dir):
    if budget_tokens is None:
        return messages
    # 形が正しいかは先に確かめる（不正な発言は数えずに ValueError にする）
    messages_to_prompt(messages)
    tok = None
    if model_dir:
        try:
            tok = hf_tokenizer.load(os.path.join(model_dir, "tokenizer.json"))
        except (InputError, OSError):
            tok = None  # 読めない時は chat_tokens の概算（バイト数）に戻す
    items = [{"role": m["role"], "text": m["content"],
              "tokens": chat_tokens.count_tokens(None, m["content"], tokenizer=tok)["tokens"]}
             for m in messages]
    kept = chat_context_budget.trim_context(items, budget_tokens)["kept"]
    return [messages[i] for i in kept]


# {"責務":{"parse_chat":"POST /v1/chat/completions の本文を検査して、生成の値にする"},
#  "処理":["model は配信の名前（無ければ先頭）から選ぶ","stream は真偽値だけを受け付ける（真なら SSE で返す。U947）","max_tokens・temperature・seed の型と範囲を確かめる"],
#  "引数":{"body":"JSON を読んだ本文","names":"model_names の辞書","budget_tokens":"文脈の予算（None なら全部送る。D06）"},
#  "戻り値":"(モデル名, フォルダ, prompt, max_new, temperature, seed)","エラー":"形の誤りは ValueError、未知の model は LookupError"}
def parse_chat(body, names, budget_tokens=CONTEXT_BUDGET_TOKENS):
    if not isinstance(body, dict):
        raise ValueError("本文は JSON の辞書にしてください")
    model = body.get("model", next(iter(names)))
    if not isinstance(model, str) or model not in names:
        raise LookupError("未知の model です: " + str(model)[:80])
    if not isinstance(body.get("stream", False), bool):
        raise ValueError("stream は真偽値（true または false）にしてください")
    messages = budget_messages(body.get("messages"), budget_tokens, names[model])
    prompt = messages_to_prompt(messages)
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


# {"責務":{"stream_pieces":"完成した応答の文を、一文字ずつの並びにする（ストリームの送り単位）"},
#  "処理":["文字（Unicode の一文字）ごとに一つ返す","生成は逐次ではないため、完成後に分けて送る"],
#  "引数":{"text":"完成した応答の文字列"},"戻り値":"一文字ずつの iterable","エラー":"なし"}
def stream_pieces(text):
    # 空の文字列なら何も返さない（空の応答は content の行を作らない）
    for ch in text:
        yield ch


# {"責務":{"sse_data":"一つの辞書を SSE の一行（data: で始まり空行で終わる）にする"},
#  "処理":["JSON を ensure_ascii なしで UTF-8 にする","data: の行と空行を付ける"],
#  "引数":{"doc":"JSON にできる辞書"},"戻り値":"UTF-8 のバイト列（data: 行と空行）","エラー":"なし"}
def sse_data(doc):
    return ("data: " + json.dumps(doc, ensure_ascii=False) + "\n\n").encode("utf-8")


# {"責務":{"chunk_doc":"ストリームの一行（chat.completion.chunk）を作る"},
#  "引数":{"cid":"応答の id","created":"作成時刻（秒）","model":"モデル名","content":"この行で送る文字列","finish_reason":"最後の行の終了の理由（途中は None）"},
#  "戻り値":"{id, object: chat.completion.chunk, created, model, choices:[{index, delta:{content}, finish_reason}]}","エラー":"なし"}
def chunk_doc(cid, created, model, content, finish_reason=None, role=False):
    delta = {"role": "assistant", "content": content} if role else {"content": content}
    return {"id": cid, "object": "chat.completion.chunk", "created": created, "model": model,
            "choices": [{"index": 0, "delta": delta, "finish_reason": finish_reason}]}


# {"責務":{"sse_lines":"ストリームの全行を順に作る（最初は role だけの行、次に文字ごとの行、最後に終了の理由と [DONE]）"},
#  "処理":["最初の行は role と空の content を送る","pieces の各文字を content の行にする","途中で例外が起きたら、終了の理由の行を送らずに [DONE] で終える（error の行は出さない・U2502）","最後まで行けば finish_reason の行と [DONE] を返す"],
#  "引数":{"model":"モデル名","gen":"generate_text の結果（text・stopped を使う）","pieces":"送る文字の iterable（省略時は stream_pieces(gen の text)）"},
#  "戻り値":"SSE の一行（bytes）の generator","エラー":"途中の例外は外へ投げない（その時点までの本文で [DONE] を返す）",
#  "補足":["途中で終えた応答は finish_reason の行が無いため、受け取る側（openai_client）では incomplete になる（既存の規則と合わせる）","書き込みの失敗（切断）は GeneratorExit や OSError として呼び手へ伝わる。ここでは握りつぶさない"]}
def sse_lines(model, gen, pieces=None):
    cid = "chatcmpl-" + os.urandom(6).hex()
    created = int(time.time())
    if pieces is None:
        pieces = stream_pieces(gen["text"])
    yield sse_data(chunk_doc(cid, created, model, "", role=True))
    try:
        for piece in pieces:
            yield sse_data(chunk_doc(cid, created, model, piece))
    except Exception:  # noqa: BLE001 途中の失敗は理由を含めず、その時点までの本文で終える（U2502）
        yield b"data: [DONE]\n\n"
        return
    reason = "stop" if gen["stopped"] else "length"
    yield sse_data(chunk_doc(cid, created, model, "", finish_reason=reason))
    yield b"data: [DONE]\n\n"


# {"責務":{"add_markdown_warning":"応答の文を markdown_check で検査し、問題があれば末尾に警告の文を添える（W09・既定では使わない）"},
#  "処理":["enabled が偽なら文を変えずに返す（既定の挙動）","enabled が真なら markdown_check.check_markdown で検査する","ok なら文を変えずに返す。問題があれば改行二つと警告の行を末尾へ足す"],
#  "引数":{"text":"生成された応答の文字列","enabled":"検査を行うか（既定は偽）"},
#  "戻り値":"文字列（問題が無い・無効の時は text そのもの）",
#  "副作用":"なし",
#  "エラー":"text が str でない時は ValueError（check_markdown と同じ）",
#  "補足":"警告は応答の本文に続けて入る。表示側が Markdown を崩さないよう、区切りは空行にする"}
def add_markdown_warning(text, enabled=False):
    # 既定（無効）の時は検査せず、応答の文をそのまま返す。
    if not enabled:
        return text
    result = markdown_check.check_markdown(text)
    if result["ok"]:
        return text
    return text + "\n\n[表示の注意] " + "；".join(result["errors"])


# {"責務":{"with_openai":"既存の要求処理に、GET /v1/models と POST /v1/chat/completions を足した派生クラスを返す"},
#  "処理":["/v1/models の GET と /v1/chat/completions の POST だけを扱い、他は元の処理へ渡す","生成は serve_common.slot の枠を取れた時だけ行う（取れなければ 429）","markdown_check が真なら、生成の応答に add_markdown_warning で警告を添える（既定は偽で従来どおり）"],
#  "引数":{"base":"既存の要求処理クラス","kind":"ngram・neural・package","model_dirs":"成果物のフォルダ（一覧も可）","markdown_check":"応答に Markdown の警告を添えるか（既定は偽）"},"戻り値":"派生クラス",
#  "エラー":"本文の誤りは 400、未知の model は 404、生成の失敗は 500、枠なしは 429（OpenAI 形の error）"}
def with_openai(base, kind, model_dirs, markdown_check=False):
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
                # 既存の一覧に、文脈の予算の項目を足して返す（画面が上限に使う。既存の項目は変えない）
                return self._oai_json(200, dict(models_doc(names), **budget_fields(CONTEXT_BUDGET_TOKENS)))
            return super().do_GET()

        # {"責務":{"_oai_stream":"SSE（text/event-stream）で応答を流す（U947）"},"引数":{"model":"モデル名","gen":"generate_text の結果"},"戻り値":"なし",
        #  "処理":["ヘッダを送り、sse_lines の行を一つずつ書く","接続を閉じる（HTTP/1.0 の既定と同じ）"],
        #  "副作用":{"通信":"SSE を書く"},"エラー":"書き込みの失敗（切断）は静かに止める"}
        def _oai_stream(self, model, gen):
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream; charset=utf-8")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Connection", "close")
            self.end_headers()
            self.close_connection = True
            try:
                for line in sse_lines(model, gen):
                    self.wfile.write(line)
                self.wfile.flush()
            except OSError:
                return  # 相手が切断した時は、残りを書かずに終える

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
            # 生成が終わってから枠を返し、ストリームは枠の外で流す（生成の失敗は流す前に 500 で返す）
            # 警告は非ストリームとストリームの両方に効くよう、流す前の本文へ添える（既定は偽なので変化なし）
            if markdown_check:
                gen = dict(gen, text=add_markdown_warning(gen["text"], True))
            if body.get("stream", False) is True:
                return self._oai_stream(model, gen)
            self._oai_json(200, chat_doc(model, prompt, gen))

    return OpenAIHandler
