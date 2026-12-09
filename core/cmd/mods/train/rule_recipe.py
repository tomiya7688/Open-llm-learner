# 学習しない Recipe（キーワード・正規表現・テンプレート）。重みを学習せず、保存した規則で照合と整形を行う。
# {"責務":{"module":"規則（語・パターン・テンプレート）を rule.json に保存し、その規則で照合・整形を行う"},
#  "処理":["build: 種類と params を検査して rule.json を書く（学習の手順は無い）","run: rule.json を読み、種類に応じて照合または整形する"],
#  "補足":"成果物は小さな JSON。神経の重みは使わない。正規表現は時間の上限を持たないため、パターンと入力の長さで抑える。"}
import json

import artifact_size
import os
import re
import string



FORMAT = "open-llm-learner.rule"  # 成果物の形式名（rule.json の format）
FORMAT_VERSION = "1"
KINDS = ("keyword", "regex", "template")
MAX_TERMS = 50
MAX_TERM_CHARS = 100
MAX_PATTERN_CHARS = 200
MAX_TEMPLATE_CHARS = 2000
MAX_INPUT_BYTES = 4096
MAX_MATCHES = 50


# {"責務":{"_check_params":"種類ごとの params を検査し、正しい形に直した辞書を返す"},
#  "引数":{"kind":"keyword・regex・template のいずれか","params":"種類に応じた辞書"},
#  "戻り値":"検査済みの params",
#  "エラー":"種類・長さ・形の誤りは ValueError"}
def _check_params(kind, params):
    if not isinstance(params, dict):
        raise ValueError("params は辞書にしてください")
    if kind == "keyword":
        terms = params.get("terms")
        if not isinstance(terms, list) or not (1 <= len(terms) <= MAX_TERMS):
            raise ValueError("keyword の terms は 1 件から 50 件の文字列の配列にしてください")
        for t in terms:
            if not isinstance(t, str) or not t or len(t) > MAX_TERM_CHARS:
                raise ValueError("keyword の各語は空でない文字列で 100 文字以内にしてください")
        return {"terms": list(terms)}
    if kind == "regex":
        pattern = params.get("pattern")
        if not isinstance(pattern, str) or not pattern or len(pattern) > MAX_PATTERN_CHARS:
            raise ValueError("regex の pattern は空でない文字列で 200 文字以内にしてください")
        try:
            re.compile(pattern)
        except re.error as e:
            raise ValueError("regex の pattern がコンパイルできません: " + str(e))
        return {"pattern": pattern}
    template = params.get("template")
    if not isinstance(template, str) or not template or len(template) > MAX_TEMPLATE_CHARS:
        raise ValueError("template は空でない文字列で 2000 文字以内にしてください")
    return {"template": template}


# {"責務":{"rule_build":"種類と params を検査し、rule.json を out_dir に書く（学習は行わない）"},
#  "処理":["kind が許された種類かを確かめる","params を検査する","format・版・kind・params を rule.json に書く"],
#  "引数":{"req":"kind・params・out_dir を持つ辞書"},
#  "戻り値":"kind・out_dir・format を持つ辞書",
#  "副作用":{"ファイル":"out_dir に rule.json を書く"},
#  "エラー":"入力の誤りは ValueError"}
def rule_build(req):
    kind = req.get("kind")
    if kind not in KINDS:
        raise ValueError("kind は keyword・regex・template のいずれかにしてください")
    out_dir = req.get("out_dir")
    if not isinstance(out_dir, str) or not out_dir:
        raise ValueError("out_dir を指定してください")
    params = _check_params(kind, req.get("params"))
    os.makedirs(out_dir, exist_ok=True)
    doc = {"format": FORMAT, "version": FORMAT_VERSION, "kind": kind, "params": params}
    with open(os.path.join(out_dir, "rule.json"), "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False)
    return {"kind": kind, "out_dir": out_dir, "format": FORMAT}


# {"責務":{"_load":"rule.json を読み、形式と種類を確かめて返す"},
#  "引数":{"model_dir":"rule.json のあるフォルダ"},
#  "戻り値":"kind と params を持つ辞書",
#  "エラー":"rule.json が無い・形式が違う・種類が不正なら ValueError"}
def _load(model_dir):
    path = os.path.join(model_dir, "rule.json")
    if not os.path.isfile(path):
        raise ValueError("rule.json が見つかりません")
    doc = json.loads(artifact_size.read_artifact_text(path))
    if doc.get("format") != FORMAT or doc.get("version") != FORMAT_VERSION:
        raise ValueError("rule.json の形式または版が違います")
    if doc.get("kind") not in KINDS:
        raise ValueError("rule.json の種類が不正です")
    return doc


# {"責務":{"_text_input":"照合する文字列を検査し、バイト数の上限を確かめる"},
#  "引数":{"text":"照合する文字列"},
#  "戻り値":"検査済みの文字列",
#  "エラー":"文字列でない・上限を超える場合は ValueError"}
def _text_input(text):
    if not isinstance(text, str):
        raise ValueError("input は文字列にしてください")
    if len(text.encode("utf-8")) > MAX_INPUT_BYTES:
        raise ValueError("input は 4096 バイト以内にしてください")
    return text


# {"責務":{"rule_run":"rule.json の規則で、照合（keyword・regex）または整形（template）を行う"},
#  "処理":["rule.json を読み、種類を得る","keyword は全ての語が含まれるかを返す","regex は一致した文字列（最大 50 件）を返す","template は values の値で欄を埋める"],
#  "引数":{"req":"model_dir と、input（照合の文字列）または values（整形の値）を持つ辞書"},
#  "戻り値":"種類に応じた辞書（keyword: matched・found、regex: matched・matches、template: text）",
#  "エラー":"入力の誤りは ValueError"}
def rule_run(req):
    doc = _load(req.get("model_dir", ""))
    kind = doc["kind"]
    params = doc["params"]
    if kind == "template":
        return {"text": _render(params["template"], req.get("values"))}
    text = _text_input(req.get("input"))
    if kind == "keyword":
        found = [t for t in params["terms"] if t in text]
        return {"matched": len(found) == len(params["terms"]), "found": found}
    matches = [m.group(0) for m in re.finditer(params["pattern"], text)][:MAX_MATCHES]
    return {"matched": bool(matches), "matches": matches}


# {"責務":{"_render":"テンプレートの {name} の欄を values の値で埋める"},
#  "処理":["values が文字列の辞書かを確かめる","欄の名前を読み、無い欄は入力の誤りにする","欄を値で置き換える"],
#  "引数":{"template":"欄を含むテンプレート","values":"欄の名前と値の辞書"},
#  "戻り値":"埋めた文字列",
#  "エラー":"values の形が違う・欄の値が無い場合は ValueError"}
def _render(template, values):
    if not isinstance(values, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in values.items()):
        raise ValueError("values は欄の名前と文字列の値の辞書にしてください")
    fields = [name for _, name, _, _ in string.Formatter().parse(template) if name is not None]
    for name in fields:
        if name not in values:
            raise ValueError("values に欄 " + name + " の値がありません")
    return template.format(**{k: values[k] for k in fields})
