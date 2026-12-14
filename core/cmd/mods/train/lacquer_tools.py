# 漆の乾燥の目安の表引き（U2401）。利用者が用意した表（湿度ごとの温度と時間の組）から、温度と湿度に対する乾燥の目安（時間）を返す。
# モジュールに乾燥の数値は持たない。表は呼び出し側が渡し、出典の無い数値は入れない。標準ライブラリだけを使う。
# {"責務":{"module":"表の検査、湿度の最も近い行の選択、温度の直線補間を行う"},
#  "処理":["_check_number: 数（bool・有限でない値を除く）であることを確かめる","_normalize_table: 表を検査し、湿度ごとに温度の昇順へ並べ替える","dry_hours: 最も近い湿度の行を選び、温度を直線補間して時間を返す"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import math


# {"責務":{"_check_number":"値が有限の数（bool を除く int・float）であることを確かめる"},
#  "処理":["bool を拒否する","int・float 以外を拒否する","inf・nan を拒否する","float に変換して返す"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":"有限の float",
#  "副作用":{},
#  "エラー":{"ValueError":"数でない・bool・有限でない値の場合"}}
def _check_number(value, name):
    # bool は int の一種だが、温度・湿度・時間としては意味がないので拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数で指定してください")
    # inf・nan は比較や補間に使えないので拒否する
    if not math.isfinite(value):
        raise ValueError(f"{name} は有限の数で指定してください")
    return float(value)


# {"責務":{"_normalize_table":"表の形と値を検査し、湿度ごとに温度の昇順へ並べた内部表を作る"},
#  "処理":["表が空でない dict か確かめる","湿度の値を有限の数として読む","各行が空でない list・tuple か確かめる","各点が (温度, 時間) の二つ組か確かめる","温度と時間を有限の数として読む","温度の昇順に並べ、同じ行の温度の重複を拒否する","湿度の値の重複（50 と 50.0 など）を拒否する"],
#  "引数":{"table":"{湿度: [(温度, 時間), ...]} の形の表"},
#  "戻り値":"{湿度(float): [(温度(float), 時間(float)), ...]} の内部表（各行は温度の昇順）",
#  "副作用":{},
#  "エラー":{"ValueError":"表が空・形が不正・数でない値・有限でない値・重複がある場合"}}
def _normalize_table(table):
    # 表は空でない dict だけを受ける
    if not isinstance(table, dict) or len(table) == 0:
        raise ValueError("表は空でない dict（{湿度: [(温度, 時間), ...]}）で指定してください")
    rows = {}
    for humidity, points in table.items():
        h = _check_number(humidity, "表の湿度")
        # 行は空でない list か tuple だけを受ける（文字列は除く）
        if isinstance(points, (str, bytes)) or not isinstance(points, (list, tuple)) or len(points) == 0:
            raise ValueError("表の各行は空でない list・tuple の (温度, 時間) で指定してください")
        pairs = []
        for point in points:
            if not isinstance(point, (list, tuple)) or len(point) != 2:
                raise ValueError("表の各点は (温度, 時間) の二つ組で指定してください")
            pairs.append((_check_number(point[0], "表の温度"), _check_number(point[1], "表の時間")))
        # 直線補間のため、温度の昇順に並べる（入力の順序に依存しない）
        pairs.sort(key=lambda p: p[0])
        for a, b in zip(pairs, pairs[1:]):
            if a[0] == b[0]:
                raise ValueError("同じ湿度の行に同じ温度が重複しています")
        rows[h] = pairs
    # 50 と 50.0 のように別の鍵が同じ値になる場合は、行が減るので検出する
    if len(rows) != len(table):
        raise ValueError("表の湿度の値が重複しています")
    return rows


# {"責務":{"dry_hours":"温度と湿度から、表を引いて乾燥の目安（時間）を返す"},
#  "処理":["表を検査して内部表を作る","温度と湿度を有限の数として読む","表にある湿度のうち最も近い値の行を選ぶ（同じ距離なら小さい方）","温度が行の範囲外なら例外にする","温度が点と一致すればその時間を返す","前後の二点で温度を直線補間して時間を返す"],
#  "引数":{"table":"{湿度: [(温度, 時間), ...]} の形の表（呼び出し側が用意する）","temp_c":"温度（℃）","humidity_pct":"湿度（％）"},
#  "戻り値":"乾燥の目安の時間（float）",
#  "副作用":{},
#  "エラー":{"ValueError":"表が不正、温度・湿度が数でない、温度が選んだ行の範囲外の場合"}}
def dry_hours(table, temp_c, humidity_pct):
    rows = _normalize_table(table)
    t = _check_number(temp_c, "温度")
    h = _check_number(humidity_pct, "湿度")
    # 湿度は補間せず、表にある値のうち最も近い行を使う（同じ距離なら小さい方）
    nearest = min(rows, key=lambda k: (abs(k - h), k))
    points = rows[nearest]
    # 表の範囲外は推測せず拒否する
    if t < points[0][0] or t > points[-1][0]:
        raise ValueError(f"温度 {t} は表の範囲（{points[0][0]} 〜 {points[-1][0]}）の外です")
    # 温度が表の点と一致するならその時間をそのまま返す
    for pt, hours in points:
        if pt == t:
            return hours
    # 前後の二点を探して直線補間する
    for (t0, h0), (t1, h1) in zip(points, points[1:]):
        if t0 < t < t1:
            return h0 + (h1 - h0) * (t - t0) / (t1 - t0)
    # 範囲内かつ一致しない場合は必ず上の補間で返るので、ここには来ない
    raise ValueError("温度を表から求められません")
