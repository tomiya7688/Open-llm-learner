# 手順の実行器（周辺スクリプト）: 学習MODの op を並べた手順（JSON）を順に実行し、結果と失敗の場所を報告する。
# {"責務":{"pipeline":"op の列を順に実行する。前の手順の結果を後の引数に ${名前.キー} で渡し、失敗したら止めて報告する"},
#  "処理":["手順の形を確かめる（op は許された名前だけ・名前は重複なし）","引数の ${名前.キー} を前の結果で置き換える","op を呼び、結果か失敗を記録する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"op の副作用に従う（手順自体は書かない）"}}
import re

MAX_STEPS = 50
REF = re.compile(r"^\$\{([A-Za-z_][A-Za-z0-9_]*)\.([A-Za-z_][A-Za-z0-9_]*)\}$")


# {"責務":{"validate":"手順の形（steps の配列・op の名前・save_as の重複・許された op）を確かめる"},
#  "引数":{"spec":"手順の辞書","allowed":"許された op の名前の集合"},"戻り値":{"steps":"検査した手順の一覧"},
#  "エラー":"形が違う・未知の op・重複した save_as・上限超えは ValueError"}
def validate(spec, allowed):
    steps = spec.get("steps") if isinstance(spec, dict) else None
    if not isinstance(steps, list) or not (1 <= len(steps) <= MAX_STEPS):
        raise ValueError(f"steps は 1〜{MAX_STEPS} 件の配列にしてください")
    names = set()
    for i, st in enumerate(steps):
        if not isinstance(st, dict) or not isinstance(st.get("op"), str):
            raise ValueError(f"{i + 1} 件目: op（文字列）を書いてください")
        if st["op"] not in allowed or st["op"] == "pipeline_run":
            raise ValueError(f"{i + 1} 件目: 許されていない op です: {st['op']}")
        if not isinstance(st.get("args", {}), dict):
            raise ValueError(f"{i + 1} 件目: args は辞書にしてください")
        name = st.get("save_as")
        if name is not None:
            if not isinstance(name, str) or not re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", name) or name in names:
                raise ValueError(f"{i + 1} 件目: save_as は重複しない識別子にしてください")
            names.add(name)
    return steps


# {"責務":{"substitute":"引数の値が ${名前.キー} なら、保存した結果から値を取り出す（それ以外はそのまま）"},
#  "引数":{"value":"引数の値","saved":"save_as の名前から結果への辞書"},"戻り値":{"value":"置き換えた値"},
#  "エラー":"参照先が無い・キーが無い時は ValueError"}
def substitute(value, saved):
    if isinstance(value, dict):
        return {k: substitute(v, saved) for k, v in value.items()}
    if isinstance(value, list):
        return [substitute(v, saved) for v in value]
    if isinstance(value, str):
        m = REF.match(value)
        if m:
            name, key = m.group(1), m.group(2)
            if name not in saved or key not in saved[name]:
                raise ValueError(f"参照先がありません: {value}")
            return saved[name][key]
    return value


# {"責務":{"run":"手順を順に実行し、各手順の結果または失敗を報告する"},
#  "処理":["validate で形を確かめる","各手順の引数を substitute で置き換える","call で op を呼ぶ。失敗したらそこで止める"],
#  "引数":{"spec":"手順の辞書","allowed":"許された op の集合","call":"op 名と引数を受けて結果を返す関数（失敗は例外）"},
#  "戻り値":{"ok":"全部成功なら真","steps":"手順ごとの {op, ok, result または error}"}}
def run(spec, allowed, call):
    steps = validate(spec, allowed)
    saved, report, ok = {}, [], True
    for i, st in enumerate(steps):
        entry = {"op": st["op"], "index": i + 1}
        try:
            args = substitute(st.get("args", {}), saved)
            result = call(st["op"], args)
        except Exception as e:  # 手順の失敗は止めて報告する（例外の種類を問わない）
            entry.update({"ok": False, "error": str(e)})
            report.append(entry)
            ok = False
            break
        entry.update({"ok": True, "result": result})
        if st.get("save_as"):
            saved[st["save_as"]] = result if isinstance(result, dict) else {}
        report.append(entry)
    return {"ok": ok, "steps": report}
