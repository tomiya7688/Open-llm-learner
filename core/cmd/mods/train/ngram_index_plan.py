"""Issue #163 の索引計画を作る純粋関数群。

ファイルの入出力、統計モデルの学習、実際の索引の作成は行いません。
分割範囲の計算、オフセットから分割番号への検索、計画の検証、索引サイズの見積もりだけを扱います。
"""

import bisect
import math


def _is_int(value):
    # 戻り値: bool を除く int 型なら True
    return isinstance(value, int) and not isinstance(value, bool)


def _is_number(value):
    # 戻り値: bool を除く int または float なら True
    return isinstance(value, (int, float)) and not isinstance(value, bool)


# {"責務":"全長を上限以下の半開区間に分割する","処理":["入力の型と範囲を検査する","0から上限刻みで区間を作り末尾を全長で切る","全長が0なら空リストを返す"],"引数":{"total_bytes":"分割する全長（0以上の整数）","shard_limit_bytes":"1分割の上限バイト数（1以上の整数）"},"戻り値":"(開始, 終了) の半開区間のリスト","エラー":"型が不正なら TypeError、範囲外なら ValueError"}
def plan_shards(total_bytes, shard_limit_bytes):
    # 型を先に検査し、bool は整数として扱わない
    if not _is_int(total_bytes):
        raise TypeError("total_bytes は整数で指定してください。")
    if not _is_int(shard_limit_bytes):
        raise TypeError("shard_limit_bytes は整数で指定してください。")
    if total_bytes < 0:
        raise ValueError("total_bytes は0以上で指定してください。")
    if shard_limit_bytes < 1:
        raise ValueError("shard_limit_bytes は1以上で指定してください。")
    if total_bytes == 0:
        return []
    ranges = []
    # 開始位置を上限刻みで進め、末尾は全長で切る
    for start in range(0, total_bytes, shard_limit_bytes):
        end = min(start + shard_limit_bytes, total_bytes)
        ranges.append((start, end))
    return ranges


# {"責務":"オフセットを含む分割番号を二分探索で求める","処理":["計画が空でないか確認する","オフセットが先頭から末尾の手前までに入るか確認する","開始位置の列に対して bisect_right で位置を求め1を引く"],"引数":{"plan":"(開始, 終了) の半開区間のリスト","offset":"検索するバイト位置（整数）"},"戻り値":"オフセットを含む分割の添字","エラー":"計画が空、または offset が [0, 末尾の終了) の外なら ValueError、型が不正なら TypeError"}
def lookup_shard(plan, offset):
    # 空の計画では検索する分割が存在しない
    if not plan:
        raise ValueError("計画が空のため検索できません。")
    if not _is_int(offset):
        raise TypeError("offset は整数で指定してください。")
    last_end = plan[-1][1]
    # 終了位置は含まないため、末尾の終了以上は範囲外
    if offset < 0 or offset >= last_end:
        raise ValueError(f"offset {offset} は範囲 [0, {last_end}) の外です。")
    starts = [start for start, _ in plan]
    # 開始位置が offset 以下の最後の分割を選ぶ
    return bisect.bisect_right(starts, offset) - 1


# {"責務":"分割計画が連続で整形されているかを検査する","処理":["リストか確認する","空の計画を報告する","各範囲の型と開始が終了より小さいことを確認する","先頭が0であること、前の終了との隙間や重複を確認する"],"引数":{"plan":"検査する分割計画"},"戻り値":"問題の説明（日本語）のリスト。問題がなければ空リスト","エラー":"例外は送出せず、問題を文字列で返す"}
def validate_plan(plan):
    # リストでなければ他の検査はできない
    if not isinstance(plan, list):
        return ["計画はリストである必要があります。"]
    if not plan:
        return ["計画が空です。"]
    messages = []
    prev_end = 0
    for index, item in enumerate(plan):
        # 各要素は2つの整数からなる組である必要がある
        if not isinstance(item, tuple) or len(item) != 2:
            return messages + [f"範囲 {index} は (開始, 終了) の組ではありません。"]
        start, end = item
        if not _is_int(start) or not _is_int(end):
            return messages + [f"範囲 {index} の開始と終了は整数である必要があります。"]
        if start >= end:
            messages.append(f"範囲 {index} の開始 {start} が終了 {end} 以上です。")
        # 先頭は0から始まる必要があるため、基準を0にして前の終了と比べる
        if start > prev_end:
            messages.append(f"範囲 {index} の前に隙間があります（{prev_end} から {start} まで）。")
        elif start < prev_end:
            messages.append(f"範囲 {index} が前の範囲と重複しています（開始 {start} < 前の終了 {prev_end}）。")
        prev_end = end
    return messages


# {"責務":"索引のバイト数を見積もる","処理":["各引数の型と範囲を検査する","件数、1件のバイト数、オーバーヘッド率を掛け合わせる","結果を整数に切り捨てて返す"],"引数":{"n_entries":"索引の件数（0以上の整数）","bytes_per_entry":"1件のバイト数（1以上の整数）","overhead_ratio":"管理情報の割合（0以上の数値）"},"戻り値":"見積もったバイト数（整数）","エラー":"型が不正なら TypeError、範囲外や非有限の値なら ValueError"}
def estimate_index_bytes(n_entries, bytes_per_entry, overhead_ratio):
    if not _is_int(n_entries):
        raise TypeError("n_entries は整数で指定してください。")
    if not _is_int(bytes_per_entry):
        raise TypeError("bytes_per_entry は整数で指定してください。")
    if not _is_number(overhead_ratio):
        raise TypeError("overhead_ratio は数値で指定してください。")
    if n_entries < 0:
        raise ValueError("n_entries は0以上で指定してください。")
    if bytes_per_entry < 1:
        raise ValueError("bytes_per_entry は1以上で指定してください。")
    # NaN と無限大は見積もりに使えないため除外する
    if not math.isfinite(overhead_ratio) or overhead_ratio < 0:
        raise ValueError("overhead_ratio は0以上の有限な数で指定してください。")
    return int(n_entries * bytes_per_entry * (1 + overhead_ratio))
