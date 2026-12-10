# 入出力の補正層（U263）。入力の正規化と、生成した文字列の後処理（停止文字列・空白・最大長）を、規則の辞書で行う。
# {"責務":{"module":"入力の改行と Unicode を揃え、生成した文字列を停止文字列・空白・最大長で補正する"},
#  "処理":["入力は NFC・LF に揃え、前後の空白を取る（任意）","出力は最初の停止文字列の手前で切る","出力は行末の空白と連続した空行を整え、最大の字数で切る"],
#  "引数":[],"戻り値":[],"副作用":"なし"}
import unicodedata

KEYS = ("nfc", "strip", "stop", "trim_lines", "collapse_blank", "max_chars")
MAX_CHARS_LIMIT = 100000


def _rules(rules):
    # {"責務":{"_rules":"補正の規則を検査し、既定を補う"},"引数":{"rules":"規則の辞書（省略可）"},"戻り値":{"rules":"検査済みの規則"},"エラー":{"ValueError":"未知の鍵・型・範囲の誤り"}}
    if rules is None:
        rules = {}
    if not isinstance(rules, dict):
        raise ValueError("rules は辞書にしてください")
    unknown = set(rules) - set(KEYS)
    if unknown:
        raise ValueError(f"未知の規則です: {', '.join(sorted(unknown))}")
    out = {"nfc": True, "strip": True, "stop": [], "trim_lines": True, "collapse_blank": True, "max_chars": 0}
    for key in ("nfc", "strip", "trim_lines", "collapse_blank"):
        if key in rules:
            if not isinstance(rules[key], bool):
                raise ValueError(f"{key} は true か false にしてください")
            out[key] = rules[key]
    if "stop" in rules:
        stop = rules["stop"]
        if not isinstance(stop, list) or len(stop) > 16 or not all(isinstance(x, str) and x for x in stop):
            raise ValueError("stop は 16 個までの空でない文字列の配列にしてください")
        out["stop"] = stop
    if "max_chars" in rules:
        m = rules["max_chars"]
        if isinstance(m, bool) or not isinstance(m, int) or not 0 <= m <= MAX_CHARS_LIMIT:
            raise ValueError(f"max_chars は 0 から {MAX_CHARS_LIMIT} の整数にしてください（0 は制限なし）")
        out["max_chars"] = m
    return out


def correct_input(text, rules=None):
    # {"責務":{"correct_input":"入力の文字列を規則に従って揃える"},"処理":["NFC に揃える（任意）","改行を LF に揃える","前後の空白を取る（任意）"],"引数":{"text":"入力の文字列","rules":"規則（省略可）"},"戻り値":{"text":"補正後の文字列"},"エラー":{"ValueError":"text が文字列でない、または規則が不正"}}
    if not isinstance(text, str):
        raise ValueError("text は文字列にしてください")
    r = _rules(rules)
    if r["nfc"]:
        text = unicodedata.normalize("NFC", text)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    if r["strip"]:
        text = text.strip()
    return text


def correct_output(text, rules=None):
    # {"責務":{"correct_output":"生成した文字列を規則に従って補正する"},"処理":["最初の停止文字列の手前で切る","行末の空白を取り、連続する空行を 1 つにまとめる（任意）","最大字数で切る（0 は制限なし）"],"引数":{"text":"生成した文字列","rules":"規則（省略可）"},"戻り値":{"text":"補正後の文字列","cut":"停止文字列で切ったかの真偽値"},"エラー":{"ValueError":"text が文字列でない、または規則が不正"}}
    if not isinstance(text, str):
        raise ValueError("text は文字列にしてください")
    r = _rules(rules)
    cut = False
    for s in r["stop"]:
        i = text.find(s)
        if i >= 0:
            text = text[:i]
            cut = True
    if r["trim_lines"]:
        text = "\n".join(line.rstrip() for line in text.split("\n"))
    if r["collapse_blank"]:
        lines, out, blank = text.split("\n"), [], False
        for line in lines:
            if line == "":
                if blank:
                    continue
                blank = True
            else:
                blank = False
            out.append(line)
        text = "\n".join(out)
    if r["max_chars"] and len(text) > r["max_chars"]:
        text = text[:r["max_chars"]]
    if r["strip"]:
        text = text.strip()
    return {"text": text, "cut": cut}


def postprocess(req):
    # {"責務":{"postprocess":"入力か出力の補正を行う（op: postprocess）"},"処理":["mode を検査する（input か output）","該当の補正を行う"],"引数":{"req":"mode（input または output）・text・rules（省略可）"},"戻り値":{"text":"補正後の文字列","cut":"出力のときだけ、停止文字列で切ったか"},"エラー":{"ValueError":"mode や入力が不正な時"}}
    mode = req.get("mode")
    if mode == "input":
        return {"text": correct_input(req.get("text"), req.get("rules"))}
    if mode == "output":
        return correct_output(req.get("text"), req.get("rules"))
    raise ValueError("mode は input か output にしてください")
