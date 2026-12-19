# モデルパッケージ（U193）。学習した成果物を役割（会話・画像生成・画像説明）に結びつけ、種類ごとに一つの入口で使う。
# {"責務":{"module":"成果物の役割を package.json に書き、種類（text・image_generate・image_describe）ごとに実行する"},
#  "処理":["役割ごとに成果物の形式を確かめ、相対パスで package.json に書く","実行では、種類と役割の組に従って会話モデル・画像生成・画像説明を呼ぶ","画像生成は会話モデルに画像の指示文を書かせ、その文で画像を作る"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"build は package.json を書く。run は、指定された out_path にだけ画像を書く"}}
import codecs
import json
import os

import atomic_io
import img2txt
import ngram
import openai_image
import txt2img

FORMAT = "open-llm-learner.package"
LANGUAGE_MODEL_FORMAT = "open-llm-learner.language-model"  # trainer が config.json に書く形式名
FORMAT_VERSION = "1"
FILE = "package.json"
NGRAM_FILE = "ngram.json"  # N-gram の会話モデルの成果物（ngram.py が書く）
KINDS = ("text", "image_generate", "image_describe")
ROLE_KIND = {"conversation": "text", "image_gen": "txt2img", "image_describe": "img2txt"}
# 画像生成の指示文を作る時の前置き。会話モデルは、この続きとして指示文を書く
INSTRUCTION = "画像の指示: {text}\n指示文: "
SYSTEM_PROMPT_FILE = "system_prompt.txt"  # 会話の指示を保存するファイル（パッケージのフォルダ直下）


# {"責務":{"_artifact_kind":"成果物のフォルダが、どの役割の成果物かを返す"},
#  "処理":["ngram.json があれば N-gram の会話モデル","config.json の format で txt2img と img2txt を見分ける","format の無い config.json（arch を持つ）は神経の会話モデル"],
#  "引数":{"model_dir":"成果物のフォルダ"},"戻り値":{"kind":"text・txt2img・img2txt のどれか、または None"},
#  "副作用":{"ファイル":"読むだけ"}}
def _artifact_kind(model_dir):
    if not isinstance(model_dir, str) or not os.path.isdir(model_dir):
        return None
    if os.path.exists(os.path.join(model_dir, NGRAM_FILE)):
        return "text"
    path = os.path.join(model_dir, "config.json")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        cfg = json.load(f)
    fmt = cfg.get("format")
    if fmt == txt2img.FORMAT:
        return "txt2img"
    if fmt == img2txt.FORMAT:
        return "img2txt"
    # 学習 MOD の言語モデル（Transformer・GRU・LSTM など）の成果物は、会話の役割に使える
    if fmt == LANGUAGE_MODEL_FORMAT or (fmt is None and "arch" in cfg):
        return "text"
    return None


# {"責務":{"package_build":"役割ごとの成果物を確かめ、package.json を書く（op: package_build）"},
#  "処理":["役割名と種類の対応を確かめる（conversation は text、image_gen は txt2img、image_describe は img2txt）","画像生成には会話モデルが必要と確かめる","相対パスで roles を書く"],
#  "引数":{"req":"out_dir（パッケージのフォルダ）・roles（役割名 → 成果物のフォルダの辞書）"},
#  "戻り値":{"out_dir":"パッケージのフォルダ","roles":"登録された役割の名前の並び"},
#  "エラー":"役割の誤り・成果物の不一致・足りない会話モデルは ValueError"}
def package_build(req):
    out_dir = req.get("out_dir")
    if not isinstance(out_dir, str) or not out_dir:
        raise ValueError("out_dir を指定してください")
    roles = req.get("roles")
    if not isinstance(roles, dict) or not roles:
        raise ValueError("roles は空でない辞書で指定してください")
    for name, folder in roles.items():
        if name not in ROLE_KIND:
            raise ValueError(f"未知の役割です: {name}")
        if _artifact_kind(folder) != ROLE_KIND[name]:
            raise ValueError(f"役割 {name} には {ROLE_KIND[name]} の成果物を指定してください")
    if "image_gen" in roles and "conversation" not in roles:
        raise ValueError("画像生成には、指示文を書く会話モデル（conversation）が必要です")
    os.makedirs(out_dir, exist_ok=True)
    rel = {name: os.path.relpath(os.path.abspath(folder), os.path.abspath(out_dir)) for name, folder in roles.items()}
    doc = {"format": FORMAT, "format_version": FORMAT_VERSION, "roles": rel}
    atomic_io.atomic_write_json(os.path.join(out_dir, FILE), doc, ensure_ascii=False, indent=2, sort_keys=True)
    return {"out_dir": out_dir, "roles": sorted(rel)}


# {"責務":{"_load":"package.json を読み、役割名と成果物の絶対パスの辞書を返す"},
#  "処理":["形式と版を確かめる","相対パスを package.json の場所から絶対パスにする","役割ごとに成果物の形式を確かめ直す"],
#  "引数":{"package_dir":"パッケージのフォルダ"},"戻り値":{"roles":"役割名 → 絶対パス"},
#  "エラー":"形式・版が違う・ファイルが無い・成果物が変わった時は ValueError"}
def _load(package_dir):
    if not isinstance(package_dir, str) or not package_dir:
        raise ValueError("package_dir を指定してください")
    path = os.path.join(package_dir, FILE)
    if not os.path.exists(path):
        raise ValueError("package.json が見つかりません")
    with open(path, encoding="utf-8") as f:
        doc = json.load(f)
    if doc.get("format") != FORMAT or doc.get("format_version") != FORMAT_VERSION:
        raise ValueError("パッケージの形式・版が違います")
    roles = {}
    for name, rel_path in doc.get("roles", {}).items():
        if name not in ROLE_KIND:
            raise ValueError(f"未知の役割です: {name}")
        folder = os.path.normpath(os.path.join(package_dir, rel_path))
        if _artifact_kind(folder) != ROLE_KIND[name]:
            raise ValueError(f"役割 {name} の成果物が変わっています")
        roles[name] = folder
    return roles


# {"責務":{"_first_line":"会話モデルの続きの、最初の行（前後の空白を除く）を返す"},
#  "引数":{"text":"続きの文字列"},"戻り値":{"line":"最初の行"},"副作用":{}}
def _first_line(text):
    return text.strip().split("\n", 1)[0].strip()


# {"責務":{"_write_text":"会話モデル（N-gram または神経）で、プロンプトの続きを作る"},
#  "処理":["N-gram の成果物なら ngram.ngram_generate を使い、プロンプトの前置きを取り除く","それ以外は trainer の generate を使い、続きだけを返す"],
#  "引数":{"model_dir":"会話モデルのフォルダ","prompt":"プロンプト","max_new_tokens":"生成する数（1〜512）","temperature":"温度","seed":"乱数の種"},
#  "戻り値":{"continuation":"プロンプトの後に続いた文字列"},"エラー":"生成の誤りは ValueError"}
def _write_text(model_dir, prompt, max_new_tokens, temperature, seed):
    if os.path.exists(os.path.join(model_dir, NGRAM_FILE)):
        res = ngram.ngram_generate({"model_dir": model_dir, "prompt": prompt, "max_new_tokens": max_new_tokens,
                                    "seed": seed})
        text = res["text"]
        return {"continuation": text[len(prompt):] if text.startswith(prompt) else text}
    # 循環を避けるため、trainer は使う時に読む
    import trainer
    res = trainer.generate({"model_dir": model_dir, "prompt": prompt, "max_new_tokens": max_new_tokens,
                            "temperature": temperature, "seed": seed})
    return {"continuation": res["continuation"]}


# {"責務": {"package_stream": "会話の返答（kind が text）を、増えた文字列の一覧として逐次返す生成器"}, "処理": ["要求を package_run と同じ規則で検査する（kind は text だけ）", "要求に system_prompt が無ければ（None）保存された system_prompt.txt を使い、_with_system で利用者の文の前に置く（空なら従来どおり）", "会話モデルが N-gram なら ngram.generate_iter、それ以外は trainer.generate_text_iter を使う", "バイトの途中で切れる字は、UTF-8 の増分の復号で崩さずに返す"], "引数": {"req": "package_dir・text・system_prompt（任意）・max_new_tokens・temperature・seed"}, "戻り値": "増えた文字列（str）を順に yield する生成器", "エラー": "誤りは ValueError（package_run と同じ規則）", "副作用": {"ファイル": "なし"}}
def package_stream(req):
    if req.get("kind", "text") != "text":
        raise ValueError("段階応答は kind が text の時だけ使えます")
    roles = _load(req.get("package_dir"))
    text = req.get("text")
    if not isinstance(text, str) or not text.strip():
        raise ValueError("text は空でない文字列にしてください")
    if "conversation" not in roles:
        raise ValueError("このパッケージに会話モデル（conversation）がありません")
    # 要求に指示が無い（None）時だけ、保存された system_prompt.txt を指示として使う（package_run と同じ規則）
    system_prompt = req.get("system_prompt")
    if system_prompt is None:
        system_prompt = _read_system_prompt(req.get("package_dir"))
    # 指示があれば、利用者の文の前に置いて要求にする（指示の誤りは生成の前に ValueError）
    prompt = _with_system(system_prompt, text)
    max_new = req.get("max_new_tokens", 40)
    if not isinstance(max_new, int) or isinstance(max_new, bool) or not (1 <= max_new <= 512):
        raise ValueError("max_new_tokens は 1 から 512 の整数にしてください")
    temperature = req.get("temperature", 0)
    seed = req.get("seed", 0)
    model_dir = roles["conversation"]
    if os.path.exists(os.path.join(model_dir, NGRAM_FILE)):
        table, order, k = ngram.ngram_load(model_dir)
        dec = codecs.getincrementaldecoder("utf-8")(errors="replace")
        for b in ngram.generate_iter(table, prompt.encode("utf-8"), order, k, max_new, seed):
            piece = dec.decode(bytes([b]))
            if piece:
                yield piece
        tail = dec.decode(b"", final=True)
        if tail:
            yield tail
        return
    import trainer
    yield from trainer.generate_text_iter({"model_dir": model_dir, "prompt": prompt, "max_new_tokens": max_new,
                                           "temperature": temperature, "seed": seed})


# {"責務":{"_system_prompt_state":"パッケージのフォルダの system_prompt.txt の有無と、空白を除いた内容の有無を返す（本文は返さない）"},
#  "処理":["ファイルが無ければ exists と has_content を false にする","ファイルがあれば UTF-8 で読み、前後の空白を除いて空かを確かめる","本文は戻り値に入れない"],
#  "引数":{"package_dir":"パッケージのフォルダ"},"戻り値":{"exists":"ファイルの有無（bool）","has_content":"空白を除いた内容の有無（bool）"},
#  "エラー":"読めないファイルは OSError、UTF-8 でない内容は UnicodeDecodeError（呼び出し側へ返す）","副作用":{"ファイル":"読むだけ"}}
def _system_prompt_state(package_dir):
    path = os.path.join(package_dir, SYSTEM_PROMPT_FILE)
    if not os.path.isfile(path):
        return {"exists": False, "has_content": False}
    with open(path, encoding="utf-8") as f:
        text = f.read()
    return {"exists": True, "has_content": text.strip() != ""}


# {"責務":{"_read_system_prompt":"パッケージのフォルダの system_prompt.txt の本文を返す。ファイルが無ければ None を返す"},"処理":["ファイルが無ければ None を返す","ファイルがあれば UTF-8 で読み、本文をそのまま返す（前後の空白は除かない）"],"引数":{"package_dir":"パッケージのフォルダ"},"戻り値":{"text":"保存された会話の指示の本文、またはファイルが無い時は None"},"エラー":"読めないファイルは OSError、UTF-8 でない内容は UnicodeDecodeError（呼び出し側へ返す）","副作用":{"ファイル":"読むだけ"}}
def _read_system_prompt(package_dir):
    # 指示ファイルが無ければ None を返し、呼び出し側で指示なしとして扱わせる
    path = os.path.join(package_dir, SYSTEM_PROMPT_FILE)
    if not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8") as f:
        return f.read()


# {"責務":{"package_system_prompt_save":"会話の指示を、パッケージのフォルダの system_prompt.txt に保存する（op: package_system_prompt_save）。空白だけの指示は無しとして、ファイルを消す"},
#  "処理":["package.json を確かめ、パッケージとして読めるかを確かめる","指示が None または空白だけなら system_prompt.txt を消す（無ければ何もしない）","それ以外は前後の空白を除いた指示を atomic に書く"],
#  "引数":{"req":"package_dir・system_prompt（文字列・必須）"},
#  "戻り値":{"exists":"保存後にファイルがあるか（bool）","has_content":"保存後に内容があるか（bool）"},
#  "エラー":"パッケージの誤り・system_prompt が文字列でないのは ValueError",
#  "副作用":{"ファイル":"パッケージのフォルダの system_prompt.txt を書く、または消す"}}
def package_system_prompt_save(req):
    package_dir = req.get("package_dir")
    _load(package_dir)
    system_prompt = req.get("system_prompt")
    if system_prompt is not None and not isinstance(system_prompt, str):
        raise ValueError("system_prompt は文字列にしてください")
    path = os.path.join(package_dir, SYSTEM_PROMPT_FILE)
    text = (system_prompt or "").strip()
    # 空白だけの指示は無しとして扱い、古いファイルを残さない
    if text == "":
        if os.path.isfile(path):
            os.remove(path)
        return {"exists": False, "has_content": False}
    atomic_io.atomic_write(path, text.encode("utf-8"))
    return {"exists": True, "has_content": True}


# {"責務":{"package_describe":"パッケージの役割と種類の記述を返す。会話の指示（system_prompt）が空でなく入っているかを system_prompt に入れる"},
#  "処理":["package_dir から役割を読み、種類ごとに使えるかを書く","system_prompt が無い（None）なら指示なし（false）","文字列でなければ ValueError","前後の空白を除いて空なら指示なし（false）、残れば指示あり（true）"],
#  "引数":{"req":"package_dir・system_prompt（会話の指示・任意）"},"戻り値":{"roles":"役割の名前の並び","kinds":"種類 → {available・input・output}","http":"POST /package","system_prompt":"要求で指示が渡されたか（bool）","system_prompt_file":"system_prompt.txt の {exists・has_content}（本文は含まない）"},
#  "エラー":"パッケージの誤り・system_prompt が文字列でないのは ValueError","副作用":{"ファイル":"読むだけ"}}
def package_describe(req):
    roles = _load(req.get("package_dir"))
    # 会話の指示は保存されず、要求ごとに渡される。ここでは渡されたかだけを返す
    system_prompt = req.get("system_prompt")
    if system_prompt is not None and not isinstance(system_prompt, str):
        raise ValueError("system_prompt は文字列にしてください")
    has_system = isinstance(system_prompt, str) and system_prompt.strip() != ""
    shapes = {
        "text": ("conversation", {"text": "string"}, {"text": "string"}),
        "image_generate": ("image_gen", {"text": "string", "out_path": "string（呼び出し側のファイル）"},
                           {"prompt": "string", "out_path": "string", "width": "int", "height": "int"}),
        "image_describe": ("image_describe", {"pixels": "int の二次元配列（濃淡・0〜255）または三次元配列（RGB・各画素 3 要素）"}, {"text": "string"}),
    }
    kinds = {}
    for kind, (role, inp, out) in shapes.items():
        needed = ["conversation", role] if kind == "image_generate" else [role]
        kinds[kind] = {"available": all(r in roles for r in needed), "input": inp, "output": out}
    # 保存された会話の指示（system_prompt.txt）の有無と内容の有無だけを返す。本文は返さない
    saved = _system_prompt_state(req.get("package_dir"))
    return {"roles": sorted(roles), "kinds": kinds, "http": "POST /package", "system_prompt": has_system,
            "system_prompt_file": saved}


# {"責務":{"_fit_bytes":"文を、UTF-8 で指定のバイト数以内に切る（文字の途中では切らない）"},
#  "処理":["UTF-8 のバイト数が上限以内ならそのまま返す","超えるなら上限で切り、途中の文字は捨てる"],
#  "引数":{"text":"文字列","limit":"バイト数の上限"},"戻り値":{"text":"上限以内の文字列"},"副作用":{}}
def _fit_bytes(text, limit):
    data = text.encode("utf-8")
    if len(data) <= limit:
        return text
    return data[:limit].decode("utf-8", errors="ignore").rstrip()


# {"責務":{"_with_system":"会話の指示（system_prompt）を、利用者の文の前に置いた要求の文字列を返す"}, "処理":["system_prompt が無い（None）なら利用者の文をそのまま返す","文字列でなければ ValueError","前後の空白を除いて空なら従来どおり利用者の文だけを返す","空でなければ指示・改行・利用者の文の順に並べる"], "引数":{"system_prompt":"会話の指示（str・任意）","text":"利用者の文"}, "戻り値":{"prompt":"会話モデルに渡す要求の文字列"}, "エラー":"system_prompt が文字列でなければ ValueError", "副作用":{}}
def _with_system(system_prompt, text):
    # 指示が無い・空の時は、従来どおり利用者の文だけを要求にする
    if system_prompt is None:
        return text
    if not isinstance(system_prompt, str):
        raise ValueError("system_prompt は文字列にしてください")
    instruction = system_prompt.strip()
    if not instruction:
        return text
    # 指示を先頭に置き、応答の前に読ませる
    return instruction + "\n" + text


# {"責務":{"package_run":"種類と入力に従って、パッケージの役割を呼び、結果を返す（op: package_run）"}, "処理":["種類を確かめ、必要な役割が package.json にあるかを確かめる","text は会話モデルの返答を返す。会話の指示は、要求に system_prompt があればそれを、無ければ system_prompt.txt の本文を使い、利用者の文の前に置く（空なら置かない）","image_generate は会話モデルに指示文を書かせ、txt2img_save で out_path に画像を書く","image_describe は画像から説明文を作る"], "引数":{"req":"package_dir・kind（text・image_generate・image_describe、既定 text）・text（text と image_generate）・system_prompt（text の会話の指示、任意）・pixels（image_describe）・out_path（image_generate）・max_new_tokens（既定 40）・temperature（既定 0）・seed（既定 0）"}, "戻り値":{"kind":"種類","text":"text と image_describe の結果","prompt":"image_generate が書いた指示文","out_path":"image_generate の保存先","height":"縦","width":"横"}, "エラー":"種類・役割・入力の誤りは ValueError"}
def package_run(req):
    kind = req.get("kind", "text")
    if kind not in KINDS:
        raise ValueError(f"kind は {', '.join(KINDS)} のどれかにしてください")
    roles = _load(req.get("package_dir"))
    max_new = req.get("max_new_tokens", 40)
    if not isinstance(max_new, int) or isinstance(max_new, bool) or not (1 <= max_new <= 512):
        raise ValueError("max_new_tokens は 1 から 512 の整数にしてください")
    temperature = req.get("temperature", 0)
    seed = req.get("seed", 0)
    if kind == "image_describe":
        if "image_describe" not in roles:
            raise ValueError("このパッケージに画像説明の役割（image_describe）がありません")
        res = img2txt.img2txt_generate({"model_dir": roles["image_describe"], "pixels": req.get("pixels"),
                                        "max_new_tokens": max_new})
        return {"kind": kind, "text": res["text"]}
    text = req.get("text")
    if not isinstance(text, str) or not text.strip():
        raise ValueError("text は空でない文字列にしてください")
    if "conversation" not in roles:
        raise ValueError("このパッケージに会話モデル（conversation）がありません")
    if kind == "text":
        # 要求に指示が無い（None）時だけ、保存された system_prompt.txt を指示として使う
        system_prompt = req.get("system_prompt")
        if system_prompt is None:
            system_prompt = _read_system_prompt(req.get("package_dir"))
        # 指示があれば、利用者の文の前に置いて要求にする
        prompt = _with_system(system_prompt, text)
        res = _write_text(roles["conversation"], prompt, max_new, temperature, seed)
        return {"kind": kind, "text": res["continuation"]}
    # image_generate: 会話モデルが指示文を書き、その文で画像を作る
    if req.get("base_url"):
        return _run_external_image(roles, text, req, max_new, temperature, seed)
    if "image_gen" not in roles:
        raise ValueError("このパッケージに画像生成の役割（image_gen）がありません")
    out_path = req.get("out_path")
    if not isinstance(out_path, str) or not out_path:
        raise ValueError("out_path は空でない文字列にしてください")
    written = _first_line(_write_text(roles["conversation"], INSTRUCTION.format(text=text), max_new,
                                      temperature, seed)["continuation"])
    # 指示文が空なら、利用者の文をそのまま指示文にする（黙って空の画像を作らない）
    prompt = _fit_bytes(written or text.strip(), txt2img.MAX_TEXT)
    res = txt2img.txt2img_save({"model_dir": roles["image_gen"], "prompt": prompt, "out_path": out_path,
                                "temperature": temperature, "seed": seed})
    return {"kind": kind, "prompt": prompt, "out_path": res["out_path"], "height": res["height"],
            "width": res["width"]}


# {"責務":{"_run_external_image":"会話モデルの指示文を、ループバックの外部画像生成 Runtime へ渡して PNG を保存する（U198）"},
#  "処理":["会話モデルが指示文を書く","指示文（無ければ利用者の文）を、外部の上限に収める","openai_image で PNG を out_path に保存する"],
#  "引数":{"roles":"役割の辞書","text":"利用者の文","req":"base_url・out_path・width・height を含む要求","max_new":"指示文の最大長","temperature":"温度","seed":"乱数の種"},
#  "戻り値":{"kind":"image_generate","prompt":"外部へ渡した文","out_path":"保存先","height":"高さ","width":"幅"},
#  "副作用":{"ファイル":"out_path に PNG を書く"},"エラー":"外部の誤り・out_path の誤りは ValueError"}
def _run_external_image(roles, text, req, max_new, temperature, seed):
    out_path = req.get("out_path")
    if not isinstance(out_path, str) or not out_path:
        raise ValueError("out_path は空でない文字列にしてください")
    written = _first_line(_write_text(roles["conversation"], INSTRUCTION.format(text=text), max_new,
                                      temperature, seed)["continuation"])
    prompt = (written or text.strip())[:openai_image.MAX_PROMPT]
    res = openai_image.openai_image_generate({
        "base_url": req.get("base_url"), "prompt": prompt, "out_path": out_path,
        "width": req.get("width", 512), "height": req.get("height", 512),
        "timeout": req.get("timeout", 600)})
    return {"kind": "image_generate", "prompt": prompt, "out_path": res["out_path"],
            "height": res["height"], "width": res["width"]}
