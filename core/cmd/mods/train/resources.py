# 学習の資源の設定（U400）。PC を使う人の作業を邪魔しないよう、CPU・優先度・RAM・一時停止を扱う。
# {"責務":{"module":"スレッド数と優先度の適用、RAM 上限の見積もり検査、一時停止の印の確認"}}
import os


# {"責務":{"apply_limits":"スレッド数の上限と、プロセス優先度の引き下げを適用する"},
#  "処理":["threads が 1 以上なら torch.set_num_threads を呼ぶ","nice が 1 以上なら os.nice で増やす。失敗は例外にせず記録する"],
#  "引数":{"cfg":"学習設定（threads と nice を読む）"},
#  "戻り値":{"result":"threads_applied・nice_applied・warnings を持つ辞書"},
#  "副作用":"プロセス全体のスレッド数と優先度が変わる","エラー":"優先度の失敗は warnings に残し、学習は止めない"}
def apply_limits(cfg):
    result = {"threads_applied": 0, "nice_applied": 0, "warnings": []}
    threads = cfg.get("threads", 0)
    if threads:
        try:
            import torch
            torch.set_num_threads(threads)
            result["threads_applied"] = threads
        except Exception as e:  # スレッド数が変えられなくても学習は続ける
            result["warnings"].append(f"threads を適用できませんでした: {e}")
    nice = cfg.get("nice", 0)
    if nice:
        try:
            os.nice(nice)  # 値を増やす（優先度を下げる）。減らす方向は権限が要るため扱わない
            result["nice_applied"] = nice
        except (OSError, AttributeError) as e:  # Windows など nice が無い環境も含む
            result["warnings"].append(f"nice を適用できませんでした: {e}")
    return result


# {"責務":{"pause_requested":"一時停止の印のファイルがあるかを返す"},
#  "引数":{"path":"印のファイルのパス（空文字は印を使わない）"},"戻り値":{"requested":"印があれば True"}}
def pause_requested(path):
    return bool(path) and os.path.exists(path)


# {"責務":{"check_ram_limit":"RAM の上限の目安に学習が収まるかを hardware の見積もりで確かめる"},
#  "処理":["上限が 0 なら通す","RAM を上限に差し替えた機器情報で check_fits を呼ぶ（CPU 扱い）"],
#  "引数":{"cfg":"学習設定（ram_limit_mb を読む）","hw":"detect の結果の形"},
#  "戻り値":{"ok_reason":"(収まるか, 理由または None)"}}
def check_ram_limit(cfg, hw):
    limit = cfg.get("ram_limit_mb", 0)
    if not limit:
        return True, None
    import hardware
    limited = dict(hw, ram_bytes=limit * 2**20, vram_bytes=0)
    ok, reason = hardware.check_fits(dict(cfg, device="cpu"), limited)
    return ok, (None if ok else "RAM の上限（ram_limit_mb）を超える見込みです: " + reason)
