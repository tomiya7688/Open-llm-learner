# モデルパッケージをループバックの HTTP で配信する（U194）。チャットアプリやエージェントアプリは POST /package で種類を指定して呼ぶ。
# {"責務":{"module":"package_run を POST /package として配信し、画像生成の結果は一時ファイルから PGM の文字列にして返す"},
#  "処理":["要求の JSON を検査し、許す項目だけを package_run に渡す","画像生成は一時ファイルに書かせ、読んで返す（保存先をクライアントに決めさせない）","誤りは 400、処理中の要求は 429 で返す"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"画像生成の時だけ一時ファイルを作り、読んだ後に消す"}}
import itertools
import json
import os
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

import alternatives
import chat_tokens
import hf_tokenizer
import img2txt
import package
import serve_common
import user_hints

LOOPBACK = {"127.0.0.1"}
IMAGE_SIZE_MAX = 256  # 画面が画像を縮小する一辺の上限（画素）。画面の canvas の大きさに合わせる
ALLOWED = {"kind", "text", "pixels", "max_new_tokens", "temperature", "seed", "base_url", "width", "height", "stream", "model", "alternatives", "system_prompt"}


# {"責務":{"_packages":"配信する成果物のフォルダを、名前（フォルダ名）から引ける辞書にする"},
#  "処理":["文字列なら一つのフォルダとして扱う","名前は正規化したフォルダの末尾の名前とし、一覧の順を保つ","同じ名前が二つあれば拒否する（model で選べないため）"],
#  "引数":{"package_dirs":"フォルダの文字列、またはフォルダの一覧"},
#  "戻り値":{"packs":"名前をキー、フォルダを値とする辞書（挿入順は一覧の順）"},
#  "エラー":"空の一覧・同じ名前の重複は ValueError",
#  "補足":["フォルダの存在は確かめない（読込みは呼び出し側が行う）"]}
def _packages(package_dirs):
    if isinstance(package_dirs, str):
        package_dirs = [package_dirs]
    packs = {}
    for folder in package_dirs:
        name = os.path.basename(os.path.normpath(folder))
        if name in packs:
            raise ValueError("同じ名前の成果物は一つにしてください: " + name)
        packs[name] = folder
    if not packs:
        raise ValueError("配信する成果物が一つもありません")
    return packs


# {"責務":{"_pick":"要求の model から、使う成果物のフォルダを選ぶ"},
#  "処理":["model が無い時は一覧の先頭を使う（単一の成果物の時と同じ）","model が文字列で一覧の名前にあればその成果物を使う","それ以外（文字列でない・未知の名前）は拒否する"],
#  "引数":{"packs":"名前からフォルダへの辞書","body":"要求の辞書"},"戻り値":{"folder":"選んだ成果物のフォルダ"},
#  "エラー":"未知の model・文字列でない model は ValueError（400 にする）"}
def _pick(packs, body):
    if "model" not in body:
        return next(iter(packs.values()))
    model = body["model"]
    if not isinstance(model, str) or model not in packs:
        raise ValueError("model は配信のモデルの名前（models の id）から選んでください")
    return packs[model]


# {"責務":{"make_package_handler":"パッケージの配信の要求処理（BaseHTTPRequestHandler の派生）を作る"},
#  "処理":["成果物のフォルダを名前から引ける形にし、起動時に一つずつ読んで誤りを早く分かるようにする","要求の model で使う成果物を選ぶ"],
#  "引数":{"package_dirs":"成果物のフォルダ（一つの文字列、またはフォルダの一覧）"},"戻り値":"BaseHTTPRequestHandler の派生クラス（reload_packages で一覧を入れ替えられる。U502）",
#  "副作用":{"ファイル":"成果物を読む"},"エラー":"パッケージの読込みの失敗は ValueError",
#  "補足":["一覧は state に持ち、要求ごとに一度だけ取り出して使う（入れ替えの途中の一覧を見ない）"]}
def make_package_handler(package_dirs):
    packs = _packages(package_dirs)
    for folder in packs.values():
        package._load(folder)
    state = {"packs": packs}  # 入れ替え可能な一覧（辞書の差し替えは一度で済む）
    reload_lock = threading.Lock()

    class Handler(BaseHTTPRequestHandler):
        # {"責務":{"reload_packages":"配信を止めずに成果物の一覧を入れ替える（U502）"},
        #  "処理":["新しい一覧を作り、全ての成果物を読んで確かめる","全部読めた時だけ一覧を差し替える","一つでも読めなければ古い一覧のまま ValueError を投げる"],
        #  "引数":{"new_dirs":"新しいフォルダの一覧（None なら今の一覧を同じフォルダから読み直す）"},
        #  "戻り値":"入れ替え後の成果物の名前の一覧","副作用":{"ファイル":"成果物を読む"},"エラー":"読めない・重複・空は ValueError（一覧は変わらない）"}
        @staticmethod
        def reload_packages(new_dirs=None):
            with reload_lock:
                dirs = list(state["packs"].values()) if new_dirs is None else new_dirs
                fresh = _packages(dirs)
                for folder in fresh.values():
                    package._load(folder)
                state["packs"] = fresh
                return list(fresh)

        # {"責務":{"do_POST":"POST /package の要求を処理する"},"引数":{},"戻り値":"なし","エラー":"誤りは 400 の JSON"}
        def do_POST(self):
            with serve_common.slot() as got:
                if not got:
                    return self._error(429, "別の要求を処理中です。あとで送ってください")
                return self._handle_post()

        # {"責務":{"_handle_post":"POST /package の本文を検査して成果物を動かし、結果か誤りの応答を返す"},
        #  "処理":["経路と本文を検査し、誤りは 400","成果物を選んで生成する","記憶・容量・書込みの失敗は 500 に符号（code）と対処文（hint）を付ける（U950）"],
        #  "引数":{},"戻り値":"なし","副作用":"応答を書く","エラー":"入力の誤りは 400、記憶・容量・書込みの失敗は 500"}
        def _handle_post(self):
            if self.path != "/package":
                return self._error(404, "POST /package だけを受け付けます")
            ok, length = serve_common.length_ok(self.headers.get("Content-Length", "0"))
            if not ok:
                return self._error(400, "Content-Length が不正です")
            try:
                body = json.loads(self.rfile.read(length).decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                return self._error(400, "JSON の本文が不正です")
            if not isinstance(body, dict) or set(body) - ALLOWED:
                return self._error(400, "本文は、許された項目だけの JSON の辞書にしてください")
            packs = state["packs"]  # この要求の間は同じ一覧を使う
            try:
                package_dir = _pick(packs, body)
            except ValueError as exc:
                return self._error(400, str(exc))
            model = body.get("model")
            body = {k: v for k, v in body.items() if k != "model"}  # 選んだ成果物には model を渡さない
            if "alternatives" in body:  # 回答の複数案（U2010）。案が一つなら従来どおりの要求にする
                try:
                    alt_n = alternatives.count_of(body)
                except ValueError as exc:
                    return self._error(400, str(exc))
                if alt_n > 1 and body.get("kind", "text") != "text":
                    return self._error(400, "案の数が 2 以上のときは文の生成（kind が text）だけで使えます")
                if alt_n > 1 and body.get("stream") is True:
                    return self._error(400, "案の数が 2 以上のときは stream を使えません")
                if alt_n > 1:
                    try:
                        res = alternatives.make_alternatives(lambda b: _run(package_dir, b), body)
                    except ValueError as exc:
                        return self._error(400, str(exc))
                    return self._json(200, res)
                body = {k: v for k, v in body.items() if k != "alternatives"}
            if "stream" in body:
                if not isinstance(body["stream"], bool):
                    return self._error(400, "stream は true か false にしてください")
                if body["stream"]:
                    return self._stream(package_dir, body)
            if body.get("kind") == "capabilities":
                return self._json(200, capabilities(list(packs.values()), model))
            try:
                res = _run(package_dir, body)
            except ValueError as exc:
                return self._error(400, str(exc))
            except (MemoryError, OSError) as exc:  # 記憶・容量・書込みの失敗は符号と対処文を付ける（U950）
                msg = "%s: %s" % (type(exc).__name__, exc)
                return self._json(500, dict({"error": msg}, **user_hints.error_fields(msg)))
            self._json(200, res)

        # {"責務":{"_stream"():"会話の返答を段階的に NDJSON で返す。クライアントが切れたら生成を止める（U530）"},
        #  "処理":["生成を始め、誤りは応答の前に 400 で返す","一片ごとに切断を調べ、切れていれば generator を閉じて終える","書込みの失敗（OSError）も切断として同じに扱う"],
        #  "引数":{"package_dir":"成果物のフォルダ","body":"検査前の要求"},"戻り値":"なし","副作用":"応答を書く。切断で生成の generator を閉じる"}
        def _stream(self, package_dir, body):
            # 会話の返答を、増えた文字列ごとに NDJSON の一行として返す（最後に done の行）
            gen = None
            try:
                gen = _package_stream(dict(body, package_dir=package_dir))
                first = next(gen, None)  # 誤りは応答を始める前に見つける
            except ValueError as exc:
                return self._error(400, str(exc))
            except StopIteration:
                first = None
            self.send_response(200)
            self.send_header("Content-Type", "application/x-ndjson; charset=utf-8")
            self.send_header("Connection", "close")
            self.end_headers()
            count = 0
            # 生成しながら一つずつ書き出す（全部を作ってから返さない）
            if first is not None:
                for piece in itertools.chain([first], gen):
                    # クライアントが切れたら、生成を止めて枠を返す（U530。停止の時に配信側の生成を続けない）
                    if serve_common.client_gone(self.connection):
                        gen.close()
                        return
                    count += 1
                    try:
                        self.wfile.write((json.dumps({"text": piece}, ensure_ascii=False) + "\n").encode("utf-8"))
                        self.wfile.flush()
                    except OSError:  # 書込みの失敗も切断として、生成を止める
                        gen.close()
                        return
            self.wfile.write((json.dumps({"done": True, "pieces": count}, ensure_ascii=False) + "\n").encode("utf-8"))

        def _json(self, status, doc):
            data = json.dumps(doc, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def _error(self, status, message):
            self._json(status, {"error": message})

        def log_message(self, format, *args):
            # 標準の出力へ要求の記録を出さない（配信の出力を静かに保つ）
            return

    return Handler


# {"責務":{"_image_size":"画像説明の成果物の config.json から、画面が縮小する一辺（画素）を読む"},
#  "処理":["image_size が整数で、0 より大きく IMAGE_SIZE_MAX 以下、patch の倍数の時だけ返す","それ以外（無い・不正・bool）は None を返す"],
#  "引数":{"cfg":"config.json の辞書","patch":"パッチの一辺（画素）"},"戻り値":{"size":"一辺（画素）。使えない時は None"},
#  "補足":["img2txt は学習の画像が同じ大きさの正方形の時に image_size を書く（U476）。書かれていない従来の成果物では省かれ、その時は画面が 32×32 のまま"]}
def _image_size(cfg, patch):
    size = cfg.get("image_size")
    if isinstance(size, bool) or not isinstance(size, int):
        return None
    if size <= 0 or size > IMAGE_SIZE_MAX or size % patch:
        return None
    return size


# {"責務":{"_resource_modes":"GET /resources と同じ内容（RAM・VRAM の空きと候補）を取る。取れない時は None（U490）"},
#  "処理":["serve_main.resources_doc を呼ぶ（serve_main は本モジュールを読むため、呼び出し時に読む）","読めない・例外の時は None を返す"],
#  "戻り値":{"doc":"resources_doc の辞書。取れない時は None"},
#  "補足":["資源が読めなくても capabilities は返す（呼び出し側は resource_modes が無ければ隠す）"]}
def _resource_modes():
    try:
        import serve_main  # 循環 import を避けるため、呼び出し時にだけ読む
        return serve_main.resources_doc()
    except Exception:  # 資源が読めない環境でも機能の一覧は返す
        return None


# {"責務":{"capabilities":"この配信が使える機能と、配信に読み込んだ成果物の名前の一覧（models）を返す（kind が capabilities の要求）。取れた時は資源の値（resource_modes）も返す（U490）"},
#  "処理":["models は、配信に読み込んだ成果物の名前（フォルダ名）を一覧の順に並べる","機能（画像生成・画像説明）と画像の値は、一覧の先頭の成果物から読む","先頭の成果物の package_describe で画像生成・画像説明の役割が揃うかを調べる","画像説明の成果物の config.json から channels（1 か 3）と image_size（あれば）を読む（channels は読めなければ 1）","資源の値（GET /resources と同じ内容）を取れた時だけ resource_modes に入れる"],
#  "引数":{"package_dirs":"成果物のフォルダ（一つの文字列、またはフォルダの一覧）","model":"機能を読む成果物の名前（U501。無ければ先頭の成果物）"},
#  "戻り値":{"doc":"image_generate・image_describe・image_channels・image_patch・models・per_model（名前ごとの機能の辞書）を持ち、image_size は成果物に値がある時だけ持つ。resource_modes は取れた時だけ持つ辞書"},
#  "副作用":{"ファイル":"package.json と画像説明の config.json を読む"},
#  "補足":["読めない時は画像の機能を false にして返す（画面は機能を隠す）","トップの機能は model の成果物（無指定は先頭）の分。per_model は全ての成果物の機能を一度に返し、model を指定しても他の成果物の値は変わらない（U501）","未知の model は ValueError（配信は 400 にする）","resource_modes が無い時は従来の応答と同じ"]}
def capabilities(package_dirs, model=None):
    packs = _packages(package_dirs)
    if model is None:
        target = next(iter(packs.values()))
    else:
        target = _pick(packs, {"model": model})
    doc = _features(target)
    doc["per_model"] = {name: _features(folder) for name, folder in packs.items()}
    doc["models"] = [{"id": name} for name in packs]
    res = _resource_modes()
    if res is not None:  # 取れない時は省く（従来の応答と同じ）
        doc["resource_modes"] = res
    return doc


# {"責務":{"_features":"一つの成果物について、画像の機能と画面が画像を作る時に要る値を返す"},
#  "処理":["package_describe で画像生成・画像説明の役割が揃うかを調べる","画像説明の成果物の config.json から channels（1 か 3）と image_size（あれば）を読む"],
#  "引数":{"package_dir":"パッケージのフォルダ"},"戻り値":{"doc":"image_generate・image_describe・image_channels・image_patch を持ち、image_size は値がある時だけ持つ辞書"},
#  "副作用":{"ファイル":"package.json と画像説明の config.json を読む"},"補足":["読めない時は画像の機能を false にして返す"]}
def _features(package_dir):
    doc = {"image_generate": False, "image_describe": False, "image_channels": 1,
           "image_patch": img2txt.PATCH}
    try:
        kinds = package.package_describe({"package_dir": package_dir})["kinds"]
        doc["image_generate"] = bool(kinds["image_generate"]["available"])
        doc["image_describe"] = bool(kinds["image_describe"]["available"])
        if doc["image_describe"]:
            with open(os.path.join(package._load(package_dir)["image_describe"], "config.json"), encoding="utf-8") as f:
                cfg = json.load(f)
            doc["image_channels"] = 3 if int(cfg.get("channels", 1)) == 3 else 1
            size = _image_size(cfg, img2txt.PATCH)
            if size is not None:
                doc["image_size"] = size
    except (ValueError, OSError, KeyError, TypeError, AttributeError):
        doc["image_generate"] = doc["image_describe"] = False
        doc.pop("image_size", None)
    return doc


# {"責務":{"_add_speed":"text の応答に、生成の秒数・トークン数・token_source・tokens_per_second を足す（既存のキーは変えない。U580）"},
#  "処理":["kind が text で text が文字列の時だけ足す","トークン数は chat_tokens.count_tokens で数える（成果物の tokenizer.json があれば実測で token_source は tokenizer、無ければ UTF-8 のバイト数の概算で fallback）","秒数が 0 の時の tokens_per_second は 0.0"],
#  "引数":{"res":"package_run の結果の辞書","elapsed":"生成にかかった秒数","model_dir":"会話モデルの成果物のフォルダ（無ければ None で概算）"},"戻り値":{"res":"キーを足した辞書"},"補足":["fallback の時の tokens は概算（バイト単位）で、画面が「概算」と表示する"]}
def _add_speed(res, elapsed, model_dir=None):
    if res.get("kind") == "text" and isinstance(res.get("text"), str):
        counted = chat_tokens.count_tokens(model_dir, res["text"])
        tokens = counted["tokens"]
        res["elapsed_seconds"] = round(elapsed, 6)
        res["tokens"] = tokens
        res["token_source"] = counted["token_source"]
        res["tokens_per_second"] = round(tokens / elapsed, 3) if elapsed > 0 else 0.0
    return res


# {"責務":{"_ids_stream":"tokenizer が ids の会話モデルの返答を、増えた文字列ごとに返す生成器（U552）"},
#  "処理":["入力を package_stream と同じ規則で検査する","tokenizer.json で prompt を ID にし、trainer._sample_ids で一つずつ選ぶ","選んだ ID の列を復号し、前回の結果の続きになった時だけ増えた分を返す（途中の不完全な文字は次に回す）"],
#  "引数":{"model_dir":"ids の成果物のフォルダ","body":"text・max_new_tokens・temperature・seed"},"戻り値":"増えた文字列（str）を順に yield する生成器",
#  "副作用":{"ファイル":"成果物を読む"},"エラー":"誤りは ValueError（trainer.InputError を含む）"}
def _ids_stream(model_dir, body):
    import torch
    import trainer
    text = body.get("text")
    if not isinstance(text, str) or not text.strip():
        raise ValueError("text は空でない文字列にしてください")
    max_new = body.get("max_new_tokens", 40)
    if not isinstance(max_new, int) or isinstance(max_new, bool) or not (1 <= max_new <= 512):
        raise ValueError("max_new_tokens は 1 から 512 の整数にしてください")
    temperature = body.get("temperature", 0)
    seed = body.get("seed", 0)
    if not trainer.is_int(seed) or not (0 <= seed <= trainer.MAX_SEED):
        raise ValueError(f"seed は 0 から {trainer.MAX_SEED} までの整数にしてください")
    if not trainer.is_number(temperature) or float(temperature) < 0:
        raise ValueError("temperature は 0 以上の有限な数にしてください")
    hf = hf_tokenizer.load(os.path.join(model_dir, "tokenizer.json"))
    device = trainer.pick_device("auto")
    model, cfg, _ = trainer.load_model(model_dir, device, ids_ok=True)
    ids = hf.encode(text)
    if not ids or len(ids) > cfg["context"] or not all(0 <= i < cfg["vocab_size"] for i in ids):
        raise ValueError("prompt は、文脈以内で 1 以上の ID になる文字列にしてください")
    prompt_len = len(ids)
    gen = torch.Generator().manual_seed(seed)
    prev = ""
    for nxt in trainer._sample_ids(model, ids, cfg["context"], max_new, float(temperature), gen, device):
        ids.append(nxt)
        cur = hf.decode(ids[prompt_len:])
        if cur.startswith(prev) and len(cur) > len(prev):  # 不完全な文字で前回と合わない間は送らない
            yield cur[len(prev):]
            prev = cur


# {"責務":{"_package_stream":"会話の段階応答の生成器を選ぶ。ids の会話モデルは _ids_stream、それ以外は package.package_stream（U552）"},
#  "処理":["kind が text で会話モデルの config.json の tokenizer が ids なら _ids_stream に回す","それ以外は package.package_stream をそのまま返す"],
#  "引数":{"req":"package_dir を含む要求の辞書"},"戻り値":"増えた文字列（str）を順に yield する生成器","エラー":"誤りは ValueError"}
def _package_stream(req):
    if req.get("kind", "text") == "text":
        conv = package._load(req.get("package_dir")).get("conversation")
        cfg_path = os.path.join(conv, "config.json") if conv else ""
        if conv and os.path.isfile(cfg_path):
            try:
                with open(cfg_path, encoding="utf-8") as f:
                    cfg = json.load(f)
            except ValueError:
                cfg = None
            if isinstance(cfg, dict) and cfg.get("tokenizer") == "ids":
                return _ids_stream(conv, req)
    return package.package_stream(req)


# {"責務":{"_run":"package_run を呼ぶ。画像生成は一時ファイルの PGM を読んで、文字列として返す"},
#  "処理":["画像生成なら一時ファイルの保存先を作り、package_run に渡す","PGM を読み、一時ファイルを消す"],
#  "引数":{"package_dir":"パッケージのフォルダ","body":"要求の辞書"},"戻り値":{"結果の辞書":"package_run の結果（画像生成は pgm を含む）"},
#  "副作用":{"ファイル":"画像生成の時だけ一時ファイルを作り、消す"},"エラー":"誤りは ValueError"}
def _run(package_dir, body):
    if body.get("kind") != "image_generate":
        start = time.perf_counter()
        res = package.package_run(dict(body, package_dir=package_dir))
        conv = None
        try:
            conv = package._load(package_dir).get("conversation")  # token 数を数える成果物（tokenizer.json があれば実測。U580）
        except (ValueError, OSError):
            pass
        return _add_speed(res, time.perf_counter() - start, conv)
    fd, path = tempfile.mkstemp(suffix=".pgm")
    os.close(fd)
    try:
        res = package.package_run(dict(body, package_dir=package_dir, out_path=path))
        with open(path, encoding="ascii") as f:
            res["pgm"] = f.read()
        res.pop("out_path", None)
        return res
    finally:
        os.remove(path)


# {"責務":{"start_package":"パッケージの配信を、ループバックの HTTP サーバーとして作る"},
#  "処理":["ホストがループバックかを確かめる","HTTPServer を作る（成果物は一つでも一覧でもよい）"],
#  "引数":{"package_dirs":"成果物のフォルダ（一つの文字列、またはフォルダの一覧。一覧の先頭が既定）","host":"ホスト（ループバックだけ）","port":"ポート（0 なら空きを使う）"},
#  "戻り値":"HTTPServer","エラー":"ループバック以外のホストは ValueError"}
def start_package(package_dirs, host="127.0.0.1", port=0):
    if host not in LOOPBACK:
        raise ValueError("配信はループバック（127.0.0.1）だけにしてください")
    return HTTPServer((host, port), make_package_handler(package_dirs))
