#!/usr/bin/env python3
# 総当たり戦の対戦結果から、勝ち点の高い順に並べた勝敗の表を作る純粋な関数。外部接続はしない。

# 対戦結果の書式（a が勝ち・b が勝ち・引き分け）
_OUTCOMES = ("a", "b", "draw")


def _check_points(value, label):
    # {"責務":{"_check_points":"勝ち点や引き分けの点数が 0 以上の整数かを確かめる"},"処理":["bool でなく int か確かめる","0 以上か確かめる"],"引数":{"value":"確かめる点数","label":"エラー文に使う項目名"},"戻り値":{},"エラー":{"ValueError":"0 以上の整数でない"},"副作用":{}}
    # bool は整数として扱わない
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError("%sは 0 以上の整数で指定してください: %r" % (label, value))


def round_robin_table(results, win_points, draw_points):
    # {"責務":{"round_robin_table":"対戦結果から各選手の勝ち・引き分け・負けと勝ち点を数え、勝ち点の高い順の表を返す"},"処理":["勝ち点の点数を検証する","対戦結果の各行を検証する","同じ組み合わせの対戦が二度ないか確かめる","各選手の勝ち・引き分け・負けを数える","勝ち点を求め、勝ち点の降順（同じなら名前の順）に並べて返す"],"引数":{"results":"(選手 a, 選手 b, 結果) の組の列。結果は a・b・draw のいずれか（a が勝ち、b が勝ち、引き分け）","win_points":"1 勝の勝ち点（0 以上の整数）","draw_points":"1 引き分けの勝ち点（0 以上の整数）"},"戻り値":{"table":"(選手, 勝ち, 引き分け, 負け, 勝ち点) の一覧"},"エラー":{"ValueError":"点数・対戦の形式・結果の書式が不正、または同じ組み合わせの対戦が二度ある"},"副作用":{},"補足":["勝ち点は勝ち数×勝ちの点数＋引き分け数×引き分けの点数で求める","選手は対戦結果に現れた者だけを表に含める","入力の列は変更しない"]}
    # 勝ち点の点数を検証する
    _check_points(win_points, "1 勝の勝ち点")
    _check_points(draw_points, "1 引き分けの勝ち点")

    # 選手ごとの [勝ち, 引き分け, 負け] を集める
    counts = {}
    # 同じ組み合わせの対戦が二度ないかを見る集合
    seen_pairs = set()
    for row in results:
        # 行は (選手 a, 選手 b, 結果) の 3 要素でなければならない
        if not isinstance(row, (tuple, list)) or len(row) != 3:
            raise ValueError("各行は (選手 a, 選手 b, 結果) の組で指定してください: %r" % (row,))
        name_a, name_b, outcome = row
        for name in (name_a, name_b):
            if not isinstance(name, str) or not name:
                raise ValueError("選手の名前は空でない文字列で指定してください: %r" % (name,))
        if name_a == name_b:
            raise ValueError("同じ選手同士の対戦はできません: %r" % (name_a,))
        if outcome not in _OUTCOMES:
            raise ValueError("結果は a・b・draw のいずれかで指定してください: %r" % (outcome,))
        # 組み合わせは順序を問わないので、名前を並べて比べる
        pair = tuple(sorted((name_a, name_b)))
        if pair in seen_pairs:
            raise ValueError("同じ組み合わせの対戦が二度あります: %r" % (pair,))
        seen_pairs.add(pair)

        # 両選手の記録を用意する
        for name in (name_a, name_b):
            counts.setdefault(name, [0, 0, 0])
        # 結果に応じて勝ち・引き分け・負けを数える（添字: 0 勝ち, 1 引き分け, 2 負け）
        if outcome == "draw":
            counts[name_a][1] += 1
            counts[name_b][1] += 1
        elif outcome == "a":
            counts[name_a][0] += 1
            counts[name_b][2] += 1
        else:
            counts[name_b][0] += 1
            counts[name_a][2] += 1

    table = []
    for name, (wins, draws, losses) in counts.items():
        # 勝ち点は勝ちと引き分けの点数の合計
        points = wins * win_points + draws * draw_points
        table.append((name, wins, draws, losses, points))
    # 勝ち点の高い順に、同じなら名前の順に並べる
    table.sort(key=lambda entry: (-entry[4], entry[0]))
    return table
