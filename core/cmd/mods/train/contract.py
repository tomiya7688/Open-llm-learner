# Runtime Capability Contract への接続: 各 Runtime が宣言する Capability（入出力・ストリーミング・バッチ・中止・決定性）を作り、検査する。
# 入出力の種別は judgment.RUNTIMES と一致させる（宣言と検査の食い違いを拒否する）。
# {"責務":{"contract":"Runtime の Capability 宣言を作り、契約の必須項目と judgment の種別との一致を検査する"},
#  "処理":["Runtime ごとに宣言を作る","必須項目（input・output・streaming・batching・cancellation・determinism）があるかを確かめる","入出力の種別が judgment.RUNTIMES と一致するかを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import judgment

REQUIRED = ("input", "output", "streaming", "batching", "cancellation", "determinism")

# Runtime ごとの宣言（契約の項目）。種別は judgment.RUNTIMES と合わせる。
# {"責務":{"DECLARATIONS":"Runtime 名から、Capability 宣言の辞書を引けるようにする"}}
DECLARATIONS = {
    "native": {"input": ["text"], "output": ["text"], "streaming": False, "batching": False,
               "cancellation": False, "determinism": {"seed": True, "greedy": True}},
    "linear-text": {"input": ["text"], "output": ["label"], "streaming": False, "batching": False,
                    "cancellation": False, "determinism": {"seed": False, "greedy": True}},
    "strata": {"input": ["text"], "output": ["text"], "streaming": False, "batching": False,
               "cancellation": True, "determinism": {"seed": False, "greedy": False}},
    "image-gen": {"input": ["text"], "output": ["image"], "streaming": False, "batching": False,
                  "cancellation": False, "determinism": {"seed": True, "greedy": False}},
    "image-label": {"input": ["image"], "output": ["label"], "streaming": False, "batching": False,
                    "cancellation": False, "determinism": {"seed": True, "greedy": True}},
    "ngram-label": {"input": ["text"], "output": ["label"], "streaming": False, "batching": False,
                    "cancellation": False, "determinism": {"seed": True, "greedy": True}},
    "text-cnn-label": {"input": ["text"], "output": ["label"], "streaming": False, "batching": False,
                       "cancellation": False, "determinism": {"seed": True, "greedy": True}},
    "hybrid-label": {"input": ["text"], "output": ["label"], "streaming": False, "batching": False,
                     "cancellation": False, "determinism": {"seed": True, "greedy": True}},
    "ssm-label": {"input": ["text"], "output": ["label"], "streaming": False, "batching": False,
                  "cancellation": False, "determinism": {"seed": True, "greedy": True}},
}


# {"責務":{"declare":"Runtime の Capability 宣言を、必須項目と種別の一致を検査してから返す"},
#  "処理":["宣言を引く","必須項目を確かめる","入出力の種別を judgment.RUNTIMES と照らす"],
#  "引数":{"runtime":"Runtime 名"},"戻り値":{"declaration":"宣言の辞書"},
#  "エラー":"未知の Runtime・必須項目の欠け・種別の食い違いは ValueError"}
def declare(runtime):
    if runtime not in DECLARATIONS:
        raise ValueError(f"未知の Runtime です: {runtime}")
    decl = DECLARATIONS[runtime]
    missing = [k for k in REQUIRED if k not in decl]
    if missing:
        raise ValueError(f"Runtime {runtime} の宣言に必須項目がありません: {', '.join(missing)}")
    cap = judgment.RUNTIMES[runtime]
    if set(decl["input"]) != cap["input"] or set(decl["output"]) != cap["output"]:
        raise ValueError(f"Runtime {runtime} の宣言の種別が judgment の定義と食い違います")
    return decl


# {"責務":{"contract_op":"全 Runtime の宣言を返す（op: runtime_contract）"},
#  "引数":{"req":"（未使用）"},"戻り値":{"runtimes":"Runtime 名から宣言への辞書"},"エラー":"宣言の検査に失敗すると ValueError"}
def contract_op(req):
    return {"runtimes": {name: declare(name) for name in sorted(DECLARATIONS)}}
