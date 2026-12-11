# チェックポイントの保持上限（U441）。定期保存した世代ファイルを、個数・合計容量・空きの下限に収まるよう古い順に消す。
# {"責務":{"module":"定期保存の世代ファイル（checkpoint-step<8桁>.pt）だけを対象に、保持上限を守る"},
#  "処理":["世代ファイルの名前の規則を決める","空き下限・個数・合計容量を超えたら、最新と最良を除いて古い順に消す","消せずに超える時は警告を返す"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"保存先の世代ファイルを消す。それ以外のファイルには触れない"}}
import os
import re
import shutil

# 世代ファイルの名前。この形に完全に一致するものだけを自分の保存とみなす
GENERATION_RE = re.compile(r"^checkpoint-step(\d{8})\.pt$")
LATEST_NAME = "checkpoint.pt"  # 再開に使う最新の保存（消さない）


# {"責務":{"generation_name":"反復数から世代ファイルの名前を作る"},
#  "引数":{"step":"完了した反復数（0 以上 99999999 以下）"},"戻り値":{"name":"ファイル名"}}
def generation_name(step):
    return f"checkpoint-step{int(step):08d}.pt"


# {"責務":{"list_generations":"保存先にある自分の世代ファイルを、反復数の古い順に列挙する"},
#  "処理":["名前の規則に一致する通常ファイルだけを拾う（見知らぬファイル・フォルダ・リンク先の無いものは除く）"],
#  "引数":{"out_dir":"保存先"},"戻り値":{"items":"(step, path, size, inode) の一覧（step の昇順）"}}
def list_generations(out_dir):
    items = []
    try:
        names = os.listdir(out_dir)
    except OSError:
        return items
    for name in names:
        m = GENERATION_RE.match(name)
        path = os.path.join(out_dir, name)
        if not m or os.path.islink(path) or not os.path.isfile(path):
            continue
        try:
            st = os.stat(path)
        except OSError:
            continue
        items.append((int(m.group(1)), path, st.st_size, st.st_ino))
    items.sort()
    return items


# {"責務":{"total_bytes":"保存先の checkpoint 関連ファイルの合計容量を数える"},
#  "処理":["最新の保存と世代ファイルの大きさを足す","同じ実体（ハードリンク）は一度だけ数える"],
#  "引数":{"out_dir":"保存先","generations":"list_generations の結果"},"戻り値":{"bytes":"合計バイト数"}}
def total_bytes(out_dir, generations):
    seen, total = set(), 0
    latest = os.path.join(out_dir, LATEST_NAME)
    paths = [(latest, None)] if os.path.isfile(latest) else []
    paths += [(p, (ino, size)) for _, p, size, ino in generations]
    for path, known in paths:
        try:
            st = os.stat(path)
        except OSError:
            continue
        if st.st_ino in seen:
            continue
        seen.add(st.st_ino)
        total += st.st_size
    return total


# {"責務":{"protected_steps":"消してはいけない反復数（最新と最良）を決める"},
#  "処理":["最新は常に守る","keep_best が真なら、損失が分かっているものの最小を守る（同値なら新しい方）"],
#  "引数":{"steps":"世代の反復数の一覧","losses":"反復数から損失への辞書（無いものは不明）","keep_best":"最良を守るか"},
#  "戻り値":{"protected":"守る反復数の集合"}}
def protected_steps(steps, losses, keep_best):
    protected = set()
    if not steps:
        return protected
    protected.add(max(steps))
    if keep_best:
        known = [(losses[s], -s) for s in steps if isinstance(losses.get(s), (int, float))]
        if known:
            protected.add(-min(known)[1])
    return protected


# {"責務":{"enforce_retention":"個数と合計容量の上限を超えた世代を、守るもの以外から古い順に消す"},
#  "処理":["最新・最良を守る集合に入れる","個数が keep_last を超える、または合計が max_bytes を超える間、最古の消せるものを消す","消せるものが尽きても超えるなら警告を足す（止めない）","消す対象が自分の世代ファイルだけであることを再確認する"],
#  "引数":{"out_dir":"保存先","keep_last":"残す最新の個数（1 以上）","max_bytes":"合計容量の上限（0 は上限なし）","keep_best":"最良を守るか","losses":"反復数から損失への辞書","extra_bytes":"これから保存する分の見込み容量（既定 0）"},
#  "戻り値":{"result":"{deleted: 消した反復数の一覧, warnings: 警告の一覧}"},"副作用":{"ファイル":"世代ファイルを消す"}}
def enforce_retention(out_dir, keep_last, max_bytes, keep_best, losses, extra_bytes=0):
    result = {"deleted": [], "warnings": []}
    gens = list_generations(out_dir)
    protected = protected_steps([g[0] for g in gens], losses, keep_best)
    while gens:
        over_count = len(gens) > keep_last
        over_bytes = bool(max_bytes) and total_bytes(out_dir, gens) + extra_bytes > max_bytes
        if not over_count and not over_bytes:
            break
        victim = next((g for g in gens if g[0] not in protected), None)
        if victim is None:
            what = "個数" if over_count else "合計容量"
            result["warnings"].append(f"{what}の上限を超えていますが、最新と最良は消せないため残しました")
            break
        if not GENERATION_RE.match(os.path.basename(victim[1])):  # 念のため。自分の名前以外は消さない
            gens.remove(victim)
            continue
        try:
            os.remove(victim[1])
            result["deleted"].append(victim[0])
        except OSError as e:
            result["warnings"].append(f"世代 {victim[0]} を消せませんでした（{e}）")
            protected.add(victim[0])  # 消せないものは対象から外し、繰り返さない
            continue
        gens.remove(victim)
    return result


# {"責務":{"ensure_free_space":"保存の直前に空きを確かめ、下限を割る時は消せる世代を古い順に消す"},
#  "処理":["min_free が 0 なら何もしない","shutil.disk_usage で空きを取る。取れなければ検査を省いて警告を残す","空きが下限未満なら、守るもの以外を古い順に消し、消した分の大きさを空きに足して見積もる","消せるものが尽きても足りなければ警告を残す（保存は続ける）"],
#  "引数":{"out_dir":"保存先","min_free":"空きの下限バイト（0 は検査なし）","keep_best":"最良を守るか","losses":"反復数から損失への辞書"},
#  "戻り値":{"result":"{deleted, warnings, free_bytes: 取れた空き（取れなければ None）}"},"副作用":{"ファイル":"世代ファイルを消す"}}
def ensure_free_space(out_dir, min_free, keep_best, losses):
    result = {"deleted": [], "warnings": [], "free_bytes": None}
    if not min_free:
        return result
    try:
        free = shutil.disk_usage(out_dir).free
    except (OSError, ValueError) as e:
        result["warnings"].append(f"空きを取れないため、空き下限の検査を省きました（{e}）")
        return result
    result["free_bytes"] = free
    gens = list_generations(out_dir)
    protected = protected_steps([g[0] for g in gens], losses, keep_best)
    for step, path, size, _ in gens:
        if free >= min_free:
            break
        if step in protected:
            continue
        try:
            os.remove(path)
        except OSError as e:
            result["warnings"].append(f"世代 {step} を消せませんでした（{e}）")
            continue
        result["deleted"].append(step)
        free += size
    if free < min_free:
        result["warnings"].append(f"空きが下限（{min_free} バイト）に足りませんが、保存は続けます")
    return result


# {"責務":{"remove_generations":"新しい学習の開始時に、前の学習の世代ファイルを全て消す"},
#  "引数":{"out_dir":"保存先"},"戻り値":{"count":"消した個数"},"副作用":{"ファイル":"自分の名前の世代ファイルだけを消す"}}
def remove_generations(out_dir):
    count = 0
    for _, path, _, _ in list_generations(out_dir):
        try:
            os.remove(path)
            count += 1
        except OSError:
            pass
    return count


# {"責務":{"link_or_copy":"世代ファイルを最新の保存（checkpoint.pt）として置く（同じ実体にして容量を二重に使わない）"},
#  "処理":["一時名へハードリンクを作って os.replace する","リンクできない場所ではコピーに切り替える"],
#  "引数":{"src":"世代ファイル","dst":"最新の保存のパス"},"副作用":{"ファイル":"dst を置き換える"}}
def link_or_copy(src, dst):
    tmp = dst + ".tmp"
    try:
        if os.path.exists(tmp):
            os.remove(tmp)
        try:
            os.link(src, tmp)
        except OSError:
            shutil.copyfile(src, tmp)
        os.replace(tmp, dst)
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise
