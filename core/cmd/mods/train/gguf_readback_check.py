# GGUF ファイルを llama-cpp-python で読み戻せるかを確かめる確認用モジュール（U3712）。
# llama_cpp.Llama でモデルを読み込めたかだけを判定し、推論は行わない。
# llama-cpp-python は任意依存のため、モジュールの読み込み時には import せず、readback の中で import する。

# {"責務":{"readback":"GGUF ファイルを CPU で読み込み、成否と失敗理由を返す"},
#  "処理":["llama_cpp を import する（無ければ error に入れて返す）","llama_cpp.Llama を n_ctx=64・verbose=False で作る","例外は捕まえて error に文字列で入れる","成功なら ok を True にする"],
#  "引数":{"path":"読み戻す GGUF ファイルのパス（str）"},
#  "戻り値":"{\"ok\": bool, \"error\": str または None}",
#  "副作用":{"ファイル":"path を読み込むだけで書き込まない","ネットワーク":"なし"},
#  "エラー":"読み込みや import の例外は送出せず、error に入れて返す"}
def readback(path):
    try:
        import llama_cpp
        # 読み込みだけを確かめるため、コンテキストは最小の 64 にする
        model = llama_cpp.Llama(model_path=path, n_ctx=64, verbose=False)
        # 解放を早めるため参照を消す
        del model
        return {"ok": True, "error": None}
    except Exception as e:
        return {"ok": False, "error": f"{type(e).__name__}: {e}"}
