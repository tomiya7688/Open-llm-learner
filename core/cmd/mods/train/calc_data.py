# calc 用の決定的なデータ生成と、答えの完全一致率の評価（U457）。
# {"責務":{"module":"seed から四則演算の式と答えを作って学習データのフォルダへ書き、学習した成果物が答えを完全に当てる割合を測る"},
#  "処理":["calc_items: seed・件数・桁数の上限から（式, 答え）の一覧を作る（同じ入力なら同じ結果）","calc_generate: 一覧を .txt に書く（1 行 1 式。学習データのフォルダ形式）","calc_exact_match: 式の続きを貪欲に生成し、答えと完全に一致した割合を返す"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"calc_generate だけが out_dir に書く"}}
import os
import random
import re

DEFAULT_MAX_DIGITS = 2   # 桁数の上限の既定（各項は 1 桁以上この桁数以下）
MAX_DIGITS_LIMIT = 6     # 桁数の上限の最大（式が context に収まる範囲）
MAX_COUNT = 1_000_000    # 1 回に作る式の最大数
OPS = ("+", "-", "*", "/")
PER_FILE = 200           # 1 ファイルに書く式の数


# {"責務":{"_check":"桁数・件数・seed・演算子の指定を検査する"},"引数":{"req":"入力の辞書"},
#  "戻り値":"(seed, count, max_digits, ops)","エラー":"範囲外・型の誤りは ValueError"}
def _check(req):
    def num(key, default, lo, hi):
        v = req.get(key, default)
        if isinstance(v, bool) or not isinstance(v, int) or not (lo <= v <= hi):
            raise ValueError(f"{key} は {lo} から {hi} の整数にしてください")
        return v
    seed = num("seed", 0, 0, 2**31 - 1)
    count = num("count", 1000, 1, MAX_COUNT)
    max_digits = num("max_digits", DEFAULT_MAX_DIGITS, 1, MAX_DIGITS_LIMIT)
    ops = req.get("ops", "".join(OPS))
    if not isinstance(ops, str) or not ops or any(c not in OPS for c in ops) or len(set(ops)) != len(ops):
        raise ValueError("ops は + - * / から重複なく選んだ空でない文字列にしてください")
    return seed, count, max_digits, ops


# {"責務":{"_term":"桁数が 1 以上 max_digits 以下の非負の整数を一つ選ぶ"},"引数":{"rng":"乱数","max_digits":"桁数の上限"},"戻り値":"整数"}
def _term(rng, max_digits):
    return rng.randint(0, 10 ** rng.randint(1, max_digits) - 1)


# {"責務":{"_one":"式と答えを一つ作る。引き算は答えが負にならず、割り算は割り切れる（割る数は 1 以上）"},
#  "引数":{"rng":"乱数","max_digits":"桁数の上限","op":"演算子"},"戻り値":"(式の文字列（= まで）, 答えの文字列)"}
def _one(rng, max_digits, op):
    a, b = _term(rng, max_digits), _term(rng, max_digits)
    if op == "+":
        ans = a + b
    elif op == "-":
        a, b = max(a, b), min(a, b)
        ans = a - b
    elif op == "*":
        ans = a * b
    else:
        b = max(b, 1)
        q = a
        a, ans = q * b, q  # 割り切れる式にするため、商から被除数を作る
    return f"{a}{op}{b}=", str(ans)


# {"責務":{"calc_items":"seed から四則演算の（式, 答え）の一覧を決定的に作る"},
#  "引数":{"req":"seed（既定 0）・count（既定 1000）・max_digits（既定 2、1〜6）・ops（既定 +-*/）"},
#  "戻り値":{"items":"[{prompt: '12+34=', answer: '46'}] の一覧"},"エラー":"範囲外の指定は ValueError",
#  "補足":"被除数の桁数は割る数との積で max_digits を超えることがある（割り算は商と割る数が上限以内）"}
def calc_items(req):
    seed, count, max_digits, ops = _check(req)
    rng = random.Random(seed)
    items = []
    for _ in range(count):
        prompt, answer = _one(rng, max_digits, rng.choice(ops))
        items.append({"prompt": prompt, "answer": answer})
    return {"items": items}


# {"責務":{"calc_generate":"式と答えを学習データのフォルダ形式（.txt、1 行 1 式）で書く（op: calc_generate）"},
#  "処理":["calc_items で一覧を作る","200 式ずつ calc-0000.txt から順に書く（同じ seed なら同じバイト列）"],
#  "引数":{"req":"calc_items の入力と out_dir（書き出し先のフォルダ）"},
#  "戻り値":{"out_dir":"書いたフォルダ","files":"書いたファイル数","count":"式の数"},
#  "副作用":{"ファイル":"out_dir に .txt を書く（既存の同名は上書き）"},"エラー":"out_dir が無い・指定の誤りは ValueError"}
def calc_generate(req):
    out_dir = req.get("out_dir")
    if not isinstance(out_dir, str) or not out_dir:
        raise ValueError("out_dir は空でない文字列にしてください")
    items = calc_items(req)["items"]
    os.makedirs(out_dir, exist_ok=True)
    files = 0
    for start in range(0, len(items), PER_FILE):
        chunk = items[start:start + PER_FILE]
        path = os.path.join(out_dir, f"calc-{files:04d}.txt")
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write("".join(f'{it["prompt"]}{it["answer"]}\n' for it in chunk))
        files += 1
    return {"out_dir": out_dir, "files": files, "count": len(items)}


# {"責務":{"extract_answer":"生成された続きから、答えの数字（先頭の連続する数字）を取り出す"},
#  "引数":{"continuation":"式（=まで）の後に生成された文字列"},"戻り値":"数字の文字列（無ければ空文字）"}
def extract_answer(continuation):
    m = re.match(r"\d+", continuation)
    return m.group(0) if m else ""


# {"責務":{"exact_match_rate":"（式, 答え）の一覧と、式の続きを返す関数から、答えが完全一致した割合を数える（モデルに依らない核）"},
#  "引数":{"items":"calc_items の items","complete":"式の文字列を受け取り、続きの文字列を返す関数"},
#  "戻り値":{"exact_match":"完全一致率（0〜1）","correct":"一致した数","total":"全体の数","misses":"外れた例（最大 5 件）"},
#  "エラー":"空の一覧は ValueError"}
def exact_match_rate(items, complete):
    if not items:
        raise ValueError("評価する式が一つもありません")
    correct, misses = 0, []
    for it in items:
        got = extract_answer(complete(it["prompt"]))
        if got == it["answer"]:
            correct += 1
        elif len(misses) < 5:
            misses.append({"prompt": it["prompt"], "answer": it["answer"], "got": got})
    return {"exact_match": correct / len(items), "correct": correct, "total": len(items), "misses": misses}


# {"責務":{"calc_exact_match":"学習した成果物に式を貪欲（temperature 0）に続けさせ、答えの完全一致率を返す（op: calc_exact_match）"},
#  "処理":["calc_items で評価の式を作る（学習と別の seed を渡すと重なりが少ない）","trainer.generate で式の続きを作る","exact_match_rate で数える"],
#  "引数":{"req":"model_dir（成果物）と calc_items の入力と device（省略時 auto）"},
#  "戻り値":{"exact_match など":"exact_match_rate と同じ"},"副作用":{"ファイル":"読むだけ"},"エラー":"成果物・指定の誤りは ValueError"}
def calc_exact_match(req):
    import trainer  # 循環の読込みを避けるため、使う時に読む
    model_dir = req.get("model_dir")
    if not isinstance(model_dir, str) or not model_dir:
        raise ValueError("model_dir は空でない文字列にしてください")
    _, _, max_digits, _ = _check(req)
    items = calc_items(req)["items"]
    max_new = 2 * max_digits + 2  # 掛け算の答えは最大で桁数の 2 倍。終端の改行の分を足す

    def complete(prompt):
        res = trainer.generate({"model_dir": model_dir, "prompt": prompt, "max_new_tokens": max_new,
                                "temperature": 0, "device": req.get("device", "auto")})
        return res["continuation"]
    return exact_match_rate(items, complete)
