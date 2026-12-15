# 同時通訳パイプラインの契約と実行器（U3505）。段（name, fn）の列を、区間の列に順に流す純粋な実行器。
# 音声認識・翻訳・音声合成の実装は含めず、外部サービスにも触れない。標準ライブラリだけを使う（時間の計測に time を使う）。
import time


# {"責務":"段の列の形を検査し、list にして返す（各段は (name, fn) の組で、name は空でない文字列、fn は呼び出せるもの）",
#  "処理":["stages が list か tuple であることを確かめる","各段が 2 要素の組であることを確かめる","name が空でない文字列であることを確かめる","fn が呼び出せることを確かめる"],
#  "引数":{"stages":"(name, fn) の列"},
#  "戻り値":{"list":"検査を通った段の list（元の列の複製）"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"stages が list・tuple でない、または fn が呼び出せない場合","ValueError":"段が (name, fn) の組でない、または name が空でない文字列でない場合"}}
def _check_stages(stages):
    if not isinstance(stages, (list, tuple)):
        raise TypeError("stages は list か tuple で指定してください")
    for i, s in enumerate(stages):
        if not isinstance(s, (list, tuple)) or len(s) != 2:
            raise ValueError(f"stages[{i}] は (name, fn) の組で指定してください")
        name, fn = s
        if not isinstance(name, str) or name == "":
            raise ValueError(f"stages[{i}] の name は空でない文字列で指定してください")
        if not callable(fn):
            raise TypeError(f"stages[{i}] の fn は呼び出せるものを指定してください")
    return list(stages)


# {"責務":"区間の列を段の列に順に流し、区間ごとの結果・失敗・段ごとの時間と件数を返す",
#  "処理":["stages と segments を検査する","段ごとの時間と件数の記録を、段の順に用意する","区間ごとに、前の段の出力を次の段へ渡す","段が例外を投げたら、その区間だけを errors に記録し、次の区間へ進む","成功した段の呼び出しを件数に数え、呼び出しにかかった時間を段ごとに足す"],
#  "引数":{"stages":"(name, fn) の列。fn は一つの入力を受け取り、出力を返す","segments":"区間の list か tuple。各区間が最初の段の入力になる"},
#  "戻り値":{"dict":"results（区間ごとの最後の段の出力。失敗した区間は None）、errors（segment・stage・error を持つ辞書の list）、stats（段ごとの name・seconds・count の list、段の順）"},
#  "副作用":"なし（外部へ通信せず、ファイルにも書かない。time.perf_counter で時間を測るだけ）",
#  "エラー":{"TypeError":"stages か segments の型が不正な場合","ValueError":"段の形が不正な場合。段の中で起きた例外は errors に記録し、ここでは投げない"},
#  "補足":"count は、その段が正常に終わった呼び出しの数。失敗した区間の後続の段は呼ばない。例外は Exception のみ捕まえ、KeyboardInterrupt などはそのまま投げる"}
def run_pipeline(stages, segments):
    stages = _check_stages(stages)
    if not isinstance(segments, (list, tuple)):
        raise TypeError("segments は list か tuple で指定してください")

    # 段ごとの時間と件数を、段の順に用意する
    stats = [{"name": name, "seconds": 0.0, "count": 0} for name, _ in stages]
    results = []
    errors = []

    for i, segment in enumerate(segments):
        value = segment
        ok = True
        for j, (name, fn) in enumerate(stages):
            t0 = time.perf_counter()
            try:
                value = fn(value)
            except Exception as e:
                # 失敗した呼び出しの時間も段の時間に入れる
                stats[j]["seconds"] += time.perf_counter() - t0
                errors.append({"segment": i, "stage": name, "error": f"{type(e).__name__}: {e}"})
                ok = False
                # この区間の後続の段は呼ばず、次の区間へ進む
                break
            stats[j]["seconds"] += time.perf_counter() - t0
            stats[j]["count"] += 1
        results.append(value if ok else None)

    return {"results": results, "errors": errors, "stats": stats}
