# 書き出した GGUF を llama-cpp-python で読み、短い応答を一度だけ生成して確かめる確認用モジュール（U3812）。
# gguf_readback_check（U3712）の読み込み確認を広げ、1 回の生成で文字列が得られたかを判定する。
# llama-cpp-python は任意依存のため、モジュールの読み込み時には import せず、reply_once の中で import する。

# {"責務":{"reply_once":"GGUF を CPU で読み込み、プロンプトに対して短い応答を一度だけ生成する"},
#  "処理":["llama_cpp を import する（無ければ error に入れて返す）","llama_cpp.Llama を n_ctx=128・verbose=False で作る","temperature=0.0 で max_tokens 以内に一度だけ生成する","生成された文字列が空なら失敗とし、空でなければ成功とする"],
#  "引数":{"path":"読み込む GGUF ファイルのパス（str）","prompt":"与える入力文（str）","max_tokens":"生成する最大トークン数（既定 8）"},
#  "戻り値":"{\"ok\": bool, \"text\": 生成文字列（str）または None, \"error\": 失敗理由（str）または None}",
#  "副作用":{"ファイル":"path を読み込むだけで書き込まない","ネットワーク":"なし"},
#  "エラー":"読み込み・生成・import の例外は送出せず、error に入れて返す"}
def reply_once(path, prompt, max_tokens=8):
    try:
        import llama_cpp
        # 応答の確認に必要な最小限の文脈長にする
        model = llama_cpp.Llama(model_path=path, n_ctx=128, verbose=False)
        try:
            # 同じ入力で同じ結果になるよう、温度は 0 にする
            out = model(prompt, max_tokens=max_tokens, temperature=0.0)
        finally:
            # 解放を早めるため参照を消す
            del model
        text = out["choices"][0]["text"]
        if not text:
            return {"ok": False, "text": None, "error": "空の応答が返りました"}
        return {"ok": True, "text": text, "error": None}
    except Exception as e:
        return {"ok": False, "text": None, "error": f"{type(e).__name__}: {e}"}
