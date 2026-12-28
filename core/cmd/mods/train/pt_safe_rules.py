# PyTorch checkpoint（.pt/.pth）を通常経路で読み込んでよいかを判定する規則（Issue #67）。
# ファイルは開かず、unpickle もしない。呼び出し側が取り出した命令名の列（ops）と、zip の名前の列（names）だけを受け取る純粋な関数の集まり。
# 実際の pickle 解析は対象外（未対応は docs/design/issue-067-pt-safe-check.md を参照）。

# 読み込ませてはいけない module.name の固定集合。ここに無いものは規則上は危険と見なさない。
DANGEROUS_GLOBALS = frozenset({
    "os.system",
    "os.popen",
    "subprocess.Popen",
    "subprocess.call",
    "subprocess.run",
    "builtins.eval",
    "builtins.exec",
    "builtins.__import__",
    "posix.system",
    "nt.system",
    "pty.spawn",
})

# 名前で関数を取り出す命令。引数に module.name が入る。
GLOBAL_OPS = ("GLOBAL", "STACK_GLOBAL")

# 任意の呼び出しや生成を起こす命令。どれも通常経路では危険として扱う。
CODE_EXEC_OPS = ("REDUCE", "INST", "OBJ", "NEWOBJ_EX")


# {"責務":{"_validate_ops":"命令の列の型を検査する"},
#  "処理":["ops が list か確かめる","各要素が dict で op が文字列、arg が文字列か None か確かめる"],
#  "引数":{"ops":"命令の列。各要素は {\"op\": 文字列, \"arg\": 文字列か None}"},
#  "戻り値":"なし（型が合えば何もしない）",
#  "副作用":"なし",
#  "エラー":"型が合わない時は ValueError（日本語）"}
def _validate_ops(ops):
    # 列そのものが list かを先に確かめる
    if not isinstance(ops, list):
        raise ValueError("命令の列（ops）は list で渡してください")
    for i, item in enumerate(ops):
        # 各命令は dict で、op は文字列であること
        if not isinstance(item, dict):
            raise ValueError(f"ops[{i}] は dict で渡してください")
        if not isinstance(item.get("op"), str):
            raise ValueError(f"ops[{i}] の op は文字列で渡してください")
        # arg は無い（None）か文字列であること
        arg = item.get("arg")
        if arg is not None and not isinstance(arg, str):
            raise ValueError(f"ops[{i}] の arg は文字列か None で渡してください")


# {"責務":{"_normalize_global":"GLOBAL の引数（\"module name\" の形）を module.name の形に直す"},
#  "処理":["前後の空白を取る","最初の空白を . に置き換える","引数が無い時は None を返す"],
#  "引数":{"arg":"命令の引数（文字列か None）"},
#  "戻り値":"module.name の文字列、または None",
#  "副作用":"なし",
#  "エラー":"なし"}
def _normalize_global(arg):
    # STACK_GLOBAL のように引数が無い命令は None のまま返す
    if arg is None:
        return None
    # pickle の GLOBAL は「module name」を空白で区切るので . に直す
    text = arg.strip()
    return text.replace(" ", ".", 1)


# {"責務":{"check_ops":"命令の列から、読み込んではいけない命令や関数の呼び出しを見つける"},
#  "処理":["命令の列の型を検査する","GLOBAL/STACK_GLOBAL の引数が危険な名前なら指摘する","CODE_EXEC_OPS の命令は必ず指摘する","指摘が無ければ safe を true にする","未知の命令名は指摘せず、そのまま通す"],
#  "引数":{"ops":"命令の列。各要素は {\"op\": 文字列, \"arg\": 文字列か None}"},
#  "戻り値":"{\"safe\": 真偽値, \"findings\": [{\"index\": 整数, \"reason\": 文字列}]}",
#  "副作用":"なし。ファイルは開かず、unpickle もしない",
#  "エラー":"型が合わない時は ValueError（日本語）"}
def check_ops(ops):
    _validate_ops(ops)
    findings = []
    for index, item in enumerate(ops):
        name = item["op"]
        # 名前で関数を取り出す命令は、危険な名前かどうかを見る
        if name in GLOBAL_OPS:
            target = _normalize_global(item.get("arg"))
            if target in DANGEROUS_GLOBALS:
                findings.append({"index": index, "reason": f"危険なグローバルの読み込み: {target}"})
        # 任意の呼び出しや生成を起こす命令は、名前によらず指摘する
        elif name in CODE_EXEC_OPS:
            findings.append({"index": index, "reason": f"code-executing opcode: {name}"})
    return {"safe": len(findings) == 0, "findings": findings}


# {"責務":{"_is_unsafe_path":"zip の名前が絶対パスか、.. を含むかを判定する"},
#  "処理":["空の名前は危険とする","/ や \\ で始まる、またはドライブ文字で始まる名前は危険とする","/ または \\ で分けた部品に .. があれば危険とする"],
#  "引数":{"name":"zip の中の名前（文字列）"},
#  "戻り値":"危険なら True、安全なら False",
#  "副作用":"なし",
#  "エラー":"なし"}
def _is_unsafe_path(name):
    # 空の名前は使えない
    if name == "":
        return True
    # 絶対パスと、ドライブ文字（C:）で始まるものを弾く
    if name.startswith("/") or name.startswith("\\"):
        return True
    if len(name) >= 2 and name[1] == ":" and name[0].isalpha():
        return True
    # .. の部品があれば、展開先の外へ出る恐れがあるので弾く
    parts = name.replace("\\", "/").split("/")
    return ".." in parts


# {"責務":{"check_zip_names":"torch の zip 形式の checkpoint として妥当な名前の並びかを判定する"},
#  "処理":["名前の列の型を検査する","空の列や危険な名前（絶対パス・..）を問題に入れる","安全な名前の最上位フォルダが1つかを確かめる","そのフォルダの下に data.pkl と version があるかを確かめる"],
#  "引数":{"names":"zip の中の名前の列（文字列の list）"},
#  "戻り値":"{\"ok\": 真偽値, \"problems\": [日本語の文字列]}。problems が空なら ok は true",
#  "副作用":"なし。zip は開かない",
#  "エラー":"型が合わない時は ValueError（日本語）"}
def check_zip_names(names):
    if not isinstance(names, list):
        raise ValueError("zip の名前の列（names）は list で渡してください")
    for i, name in enumerate(names):
        if not isinstance(name, str):
            raise ValueError(f"names[{i}] は文字列で渡してください")

    problems = []
    if not names:
        problems.append("zip の中身がありません")
        return {"ok": False, "problems": problems}

    # 危険な名前は問題に入れ、安全な名前だけで最上位フォルダを数える
    tops = set()
    for name in names:
        if _is_unsafe_path(name):
            problems.append(f"危険な名前です: {name}")
        else:
            tops.add(name.split("/")[0])

    # torch の checkpoint は最上位フォルダが1つだけのはず
    if len(tops) != 1:
        problems.append(f"最上位のフォルダは1つである必要があります（{len(tops)}個）")
        return {"ok": False, "problems": problems}

    # 最上位フォルダの下に data.pkl と version が必要
    top = next(iter(tops))
    present = set(names)
    for required in ("data.pkl", "version"):
        if f"{top}/{required}" not in present:
            problems.append(f"必要なファイルがありません: {top}/{required}")

    return {"ok": len(problems) == 0, "problems": problems}
