# txt2img（LLM による画像生成）の要求の組み立てと検査。LLM が作った指示（prompt）を、画像生成の Runtime へ渡す要求にする。
# 画像そのものは生成しない（生成は外部の画像生成 Runtime の役目）。Task と Capability の矛盾は judgment.check_task で拒否する。
# {"責務":{"txt2img":"LLM の指示を、画像生成 Runtime へ渡す要求（JSON）に組み立てて検査する"},
#  "処理":["指示の長さと空でないことを確かめる","大きさ（64〜1024 の 8 の倍数）と seed を確かめる","text→image の Task が image-gen の Capability に合うか確かめる","要求の辞書を作る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし（要求の辞書を返すだけ）"}}
import judgment

MAX_PROMPT = 1000
SIZE_MIN, SIZE_MAX = 64, 1024


# {"責務":{"build_request":"画像生成 Runtime へ渡す要求の辞書を、検査しながら作る"},
#  "処理":["prompt・width・height・seed を検査する","Task（text→image）と Runtime（image-gen）の矛盾を確かめる","要求の辞書を返す"],
#  "引数":{"req":"prompt（1〜1000 字）・width・height（64〜1024 の 8 の倍数、既定 512）・seed（0 以上、既定 0）"},
#  "戻り値":{"request":"画像生成 Runtime へ渡す要求の辞書"},
#  "エラー":"指示が空・長すぎる、大きさが範囲外、seed が負の時は ValueError"}
def build_request(req):
    prompt = req.get("prompt")
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("prompt は空でない文字列にしてください")
    if len(prompt) > MAX_PROMPT:
        raise ValueError(f"prompt は {MAX_PROMPT} 字以内にしてください")
    width, height = req.get("width", 512), req.get("height", 512)
    for name, v in (("width", width), ("height", height)):
        if not isinstance(v, int) or isinstance(v, bool) or not (SIZE_MIN <= v <= SIZE_MAX) or v % 8:
            raise ValueError(f"{name} は {SIZE_MIN}〜{SIZE_MAX} の 8 の倍数の整数にしてください")
    seed = req.get("seed", 0)
    if not isinstance(seed, int) or isinstance(seed, bool) or seed < 0:
        raise ValueError("seed は 0 以上の整数にしてください")
    judgment.check_task({"input": "text", "output": "image"}, "image-gen")
    return {"runtime": "image-gen", "request": {"prompt": prompt, "width": width, "height": height, "seed": seed}}
