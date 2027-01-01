# {"責務":"未接続の純粋な計算関数を一覧化し、一覧に載った関数だけを検査付きで呼ぶ","処理":["関数の一覧は ast で解析し、モジュールは実行しない","呼び出しは一覧にある (モジュール, 関数) だけ許す","引数名と必須引数を一覧と照合する","戻り値を JSON にできる形へ変換する"],"引数":{"index_path":"一覧 JSON のパス","base_dir":"モジュールのあるフォルダ"},"戻り値":"一覧または呼び出し結果の辞書","エラー":"未登録の関数・引数の不一致は ValueError（日本語）"}
import ast
import importlib
import json
import os
import sys

# {"責務":"1 ファイルから公開関数の一覧を作る（実行はしない）","処理":["トップレベルの def のうち _ で始まらないものを集める","引数の名前と既定値の有無を記録する"],"引数":{"path":"解析する .py のパス"},"戻り値":"関数の辞書のリスト","エラー":"構文エラーのファイルは空のリスト"}
def _functions_of(path):
    # 解析に失敗したファイルは一覧から外す
    try:
        with open(path, encoding="utf-8") as f:
            tree = ast.parse(f.read(), filename=path)
    except (SyntaxError, UnicodeDecodeError, OSError):
        return []
    module = os.path.basename(path)[:-3]
    out = []
    for node in tree.body:
        if not isinstance(node, ast.FunctionDef) or node.name.startswith("_"):
            continue
        a = node.args
        positional = a.args
        defaults_from = len(positional) - len(a.defaults)
        params = []
        for i, arg in enumerate(positional):
            params.append({"name": arg.arg, "required": i < defaults_from})
        doc = ast.get_docstring(node) or ""
        out.append({"module": module, "function": node.name, "params": params, "doc": doc.split("\n")[0][:120]})
    return out

# {"責務":"フォルダ内の対象モジュールから一覧を作り、JSON に書く","処理":["テスト・補助操作・wire 系のファイルを除く","モジュール名・関数名の順に並べる"],"引数":{"base_dir":"モジュールのフォルダ","index_path":"書き出す JSON のパス"},"戻り値":"一覧の件数","エラー":"書き込めない時は OSError を呼び出し側へ返す"}
def build_index(base_dir, index_path):
    entries = []
    for name in sorted(os.listdir(base_dir)):
        if not name.endswith(".py"):
            continue
        if name.startswith(("test_", "assist_ops_", "wire_", "_")) or name == "__init__.py":
            continue
        entries.extend(_functions_of(os.path.join(base_dir, name)))
    entries.sort(key=lambda e: (e["module"], e["function"]))
    with open(index_path, "w", encoding="utf-8") as f:
        json.dump({"entries": entries}, f, ensure_ascii=False, indent=1)
    return len(entries)

# {"責務":"一覧 JSON を読み、(モジュール, 関数) の照合表を返す","処理":["ファイルを読み、entries を辞書にする"],"引数":{"index_path":"一覧 JSON のパス"},"戻り値":"(モジュール, 関数) をキーにした辞書","エラー":"一覧が無い・壊れている時は ValueError（日本語）"}
def load_index(index_path):
    try:
        with open(index_path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        raise ValueError(f"利用者の計算の一覧を読めません: {e}")
    return {(e["module"], e["function"]): e for e in data.get("entries", [])}

# {"責務":"一覧に載った関数を検査してから呼び、結果を JSON 向けに整える","処理":["一覧にあるかを確かめる","引数名が一覧にあるか、必須引数が揃うかを確かめる","関数を呼び、例外は日本語の文にして返す","戻り値を JSON にできる形へ変換する"],"引数":{"index":"load_index の結果","base_dir":"モジュールのフォルダ","module":"モジュール名","function":"関数名","kwargs":"引数の辞書"},"戻り値":"{\"result\": 値} または {\"error\": 文}","エラー":"一覧に無い・引数が合わない時は ValueError（日本語）"}
def call_utility(index, base_dir, module, function, kwargs):
    entry = index.get((module, function))
    if entry is None:
        raise ValueError(f"一覧にない関数です: {module}.{function}")
    if not isinstance(kwargs, dict):
        raise ValueError("引数は辞書で渡してください")
    names = {p["name"]: p for p in entry["params"]}
    unknown = sorted(set(kwargs) - set(names))
    if unknown:
        raise ValueError(f"この関数にない引数があります: {', '.join(unknown)}")
    missing = sorted(p["name"] for p in entry["params"] if p["required"] and p["name"] not in kwargs)
    if missing:
        raise ValueError(f"必須の引数が足りません: {', '.join(missing)}")
    if base_dir not in sys.path:
        sys.path.insert(0, base_dir)
    try:
        func = getattr(importlib.import_module(module), function)
        value = func(**kwargs)
    except Exception as e:  # 利用者の入力で落ちても操作の応答は返す
        return {"error": f"{module}.{function} の実行に失敗しました: {type(e).__name__}: {e}"}
    try:
        json.dumps(value, ensure_ascii=False)
    except (TypeError, ValueError):
        value = repr(value)
    return {"result": value}

# {"責務":"補助操作 utility_call の入口。引数を検査して call_utility を呼ぶ","処理":["params が辞書か確かめる","module・function・kwargs の有無を確かめる","一覧の場所は既定の utility_index.json"],"引数":{"params":"module・function・kwargs を持つ辞書"},"戻り値":"call_utility の結果の辞書","エラー":"型違い・必須キー不足は TypeError / ValueError（日本語）"}
def run_utility_call(params):
    if not isinstance(params, dict):
        raise TypeError("params は辞書で渡してください")
    for key in ("module", "function"):
        if not params.get(key):
            raise ValueError(f"{key} が必要です")
    base_dir = os.path.dirname(os.path.abspath(__file__))
    index = load_index(os.path.join(base_dir, "utility_index.json"))
    return call_utility(index, base_dir, params["module"], params["function"], params.get("kwargs", {}))

# {"責務":"一覧に載った関数の一覧を返す（画面の検索欄用）","処理":["既定の utility_index.json を読む","entries をそのまま返す"],"引数":{},"戻り値":"{\"entries\": [...]}","エラー":"一覧が無い・壊れている時は ValueError（日本語）"}
def run_utility_call_list(params):
    if params is not None and not isinstance(params, dict):
        raise TypeError("params は辞書で渡してください")
    base_dir = os.path.dirname(os.path.abspath(__file__))
    index = load_index(os.path.join(base_dir, "utility_index.json"))
    return {"entries": sorted(index.values(), key=lambda e: (e["module"], e["function"]))}

# {"責務":"補助操作の登録表（一覧の取得と呼び出し）","処理":["名前と関数を対応させる"],"引数":{},"戻り値":"名前から関数への辞書","エラー":"なし"}
OPS = {"utility_call": run_utility_call, "utility_call_list": run_utility_call_list}
