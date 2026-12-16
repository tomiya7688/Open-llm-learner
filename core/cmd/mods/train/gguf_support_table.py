#!/usr/bin/env python3
# GGUF に書き出せる構造の対応表（V4105）。表にない・書けない構造は、書き出す前に拒否する。
# {"責務":{"gguf_support_table":"構造ごとに GGUF へ書けるかと理由を持ち、書き出しの入口の判定を提供する"},
#  "補足":"writable が真なのは、export_gguf が llama の名前の表（llama_tensor_names）へ 1 対 1 で写せ、読み戻しの検査（gguf_readback_check.py）を通る llama だけ。指定の五構造（transformer・gru・lstm・hybrid・moe）はどれも未対応"}

_NO_MAP = "llama.cpp に対応する構造が無い"

# 構造名 -> {"writable": 書けるか, "reason": 理由（日本語）}。理由は拒否の文言に使う（U721・U922・U923 の決定を引き継ぐ）
SUPPORTED = {
    "llama": {"writable": True, "reason": "重みの名前が llama の表に 1 対 1 で写り、読み戻しの検査を通る"},
    "transformer": {"writable": False, "reason": "出力層に bias があり、学習した値は llama.cpp の gpt2 構造に書けない（GELU の近似も未照合）"},
    "lstm": {"writable": False, "reason": "再帰の構造は llama.cpp に対応する構造が無い"},
    "gru": {"writable": False, "reason": "再帰の構造は llama.cpp に対応する構造が無い"},
    "hybrid": {"writable": False, "reason": "線形状態の層は llama.cpp の構造に無い"},
    "moe": {"writable": False, "reason": "専門家（expert）の重みの並びと router の名前が llama.cpp の MoE と未照合"},
    "ssm": {"writable": False, "reason": "状態空間の層（a_raw・B・C）は llama.cpp の mamba の名前と形に一致せず、写せない（U922）"},
    "small_encoder": {"writable": False, "reason": "双方向の符号化器で、因果の言語モデルではない。llama.cpp の対象外（U922）"},
    "diffusion": {"writable": False, "reason": "テキストの拡散（マスク拡散）の双方向の符号化器で、因果の言語モデルではない。llama.cpp の対象外（U923）"},
}


# {"責務":{"check_writable":"構造が GGUF に書けるかを表で判定する"},
#  "引数":{"structure":"構造名（文字列）"},
#  "戻り値":{"ok":"書けるなら {\"ok\": True}、書けないなら {\"ok\": False, \"reason\": 理由}"},
#  "エラー":{"ValueError":"表にない構造名（None・非文字列を含む）"}}
def check_writable(structure):
    if not isinstance(structure, str) or structure not in SUPPORTED:
        raise ValueError(f"GGUF の対応表にない構造です: {structure!r}")
    entry = SUPPORTED[structure]
    if entry["writable"]:
        return {"ok": True}
    return {"ok": False, "reason": entry["reason"]}
