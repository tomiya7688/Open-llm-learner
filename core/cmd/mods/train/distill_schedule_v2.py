# 小型モデルの蒸留で使う、教師の割合・カリキュラム順・可変容量の計算を行う純粋な関数（Issue #142）。外部依存は標準ライブラリだけ。
# {"責務":{"module":"蒸留の損失割合、難易度順の学習順、段階的に広がる幅の列を計算する。学習ループには組み込まない"}}
import math


# {"責務":"step に応じた教師の損失割合を求める","処理":["step と total_steps を検査する","teacher_first なら 1 - step/total_steps、そうでなければ step/total_steps を返す"],"引数":{"step":"現在の step（0 以上 total_steps 以下の int）","total_steps":"学習の総 step 数（1 以上の int）","teacher_first":"True なら教師の割合が 1.0 から 0.0 へ減る。False なら逆向き"},"戻り値":"教師の損失割合（0.0 以上 1.0 以下の float）","副作用":"なし","エラー":{"ValueError":["step が int でない、または bool","total_steps が int でない、1 未満、または bool","step が 0 未満または total_steps より大きい"]},"補足":"step が 0 のとき teacher_first なら 1.0、total_steps のとき 0.0 になる"}
def mix_weight(step, total_steps, teacher_first=True):
    # 整数の検査: bool は int の部分類なので先に拒否する
    if isinstance(step, bool) or not isinstance(step, int):
        raise ValueError("step は int である必要があります")
    if isinstance(total_steps, bool) or not isinstance(total_steps, int):
        raise ValueError("total_steps は int である必要があります")
    if total_steps < 1:
        raise ValueError("total_steps は 1 以上である必要があります")
    if step < 0 or step > total_steps:
        raise ValueError("step は 0 以上 total_steps 以下である必要があります")

    # 進捗の割合（0.0 から 1.0）を求め、向きに応じて教師の割合へ変換する
    progress = step / total_steps
    if teacher_first:
        return float(1.0 - progress)
    return float(progress)


# {"責務":"難易度の昇順に並べた入力の添字を求める","処理":["difficulties の型と有限性を検査する","安定ソートで添字を並べる"],"引数":{"difficulties":"各サンプルの難易度の list（空でない有限な数）"},"戻り値":"難易度の昇順に並んだ添字の list。同じ難易度は元の順序を保つ","副作用":"なし","エラー":{"ValueError":["difficulties が list でない、または空","要素が数でない、bool、または有限でない"]},"補足":"Python の sorted は安定ソートなので、同じ難易度の添字は元の順序を保つ"}
def curriculum_order(difficulties):
    # 入力の検査: list でなく、空のものは順序を作れないので拒否する
    if not isinstance(difficulties, list) or not difficulties:
        raise ValueError("difficulties は空でない list である必要があります")

    # 各要素が bool でない有限な数であることを確認する
    for value in difficulties:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("difficulties の要素は数である必要があります")
        if not math.isfinite(value):
            raise ValueError("difficulties の要素は有限な数である必要があります")

    # 難易度を鍵にして添字を並べ替える（安定ソートで同順位は元の順序を保つ）
    return sorted(range(len(difficulties)), key=lambda index: difficulties[index])


# {"責務":"step ごとの幅を、min_width から max_width へ線形に広がる整数の列として求める","処理":["引数を検査する","step ごとの進捗 t を分母 max(total_steps-1, 1) で求める","整数演算で四捨五入した幅を並べる"],"引数":{"total_steps":"学習の総 step 数（1 以上の int）","min_width":"開始時の幅（1 以上の int）","max_width":"終了時の幅（min_width 以上の int）"},"戻り値":"長さ total_steps の int の list。先頭は min_width、末尾は max_width","副作用":"なし","エラー":{"ValueError":["total_steps が int でない、1 未満、または bool","min_width が int でない、1 未満、または bool","max_width が int でない、min_width 未満、または bool"]},"補足":"total_steps が 1 のときは先頭と同じ min_width を返す。整数演算のため結果は決定的"}
def capacity_schedule(total_steps, min_width, max_width):
    # 整数の検査: bool は int の部分類なので先に拒否する
    if isinstance(total_steps, bool) or not isinstance(total_steps, int):
        raise ValueError("total_steps は int である必要があります")
    if total_steps < 1:
        raise ValueError("total_steps は 1 以上である必要があります")
    if isinstance(min_width, bool) or not isinstance(min_width, int):
        raise ValueError("min_width は int である必要があります")
    if min_width < 1:
        raise ValueError("min_width は 1 以上である必要があります")
    if isinstance(max_width, bool) or not isinstance(max_width, int):
        raise ValueError("max_width は int である必要があります")
    if max_width < min_width:
        raise ValueError("max_width は min_width 以上である必要があります")

    # 進捗の分母: 最後の step が max_width に届くよう total_steps - 1 を使う（1 のときは 1 にして 0 除算を避ける）
    denominator = max(total_steps - 1, 1)
    span = max_width - min_width
    widths = []
    for step in range(total_steps):
        # 整数の四捨五入: 浮動小数点の誤差を避けるため、掛け算と切り捨て除算で求める
        offset = (span * step * 2 + denominator) // (denominator * 2)
        widths.append(min_width + offset)
    return widths


# {"責務":"教師と生徒の損失を、step に応じた割合で混ぜる","処理":["損失の数値を有限性つきで検査する","mix_weight で教師の割合を求める","教師と生徒の損失を割合で重み付けして足す"],"引数":{"teacher_loss":"教師モデルの損失（有限な数）","student_loss":"生徒モデルの損失（有限な数）","step":"現在の step（mix_weight と同じ条件）","total_steps":"学習の総 step 数（mix_weight と同じ条件）"},"戻り値":"mix * teacher_loss + (1 - mix) * student_loss の float","副作用":"なし","エラー":{"ValueError":["損失が数でない、bool、または有限でない","step または total_steps が mix_weight の条件を満たさない"]},"補足":"教師優先（teacher_first=True）の割合で混ぜる。学習初期は教師の損失が、終盤は生徒の損失が支配的になる"}
def blend_loss(teacher_loss, student_loss, step, total_steps):
    # 損失の検査: 数で、bool でなく、有限な値だけを受け付ける
    for name, value in (("teacher_loss", teacher_loss), ("student_loss", student_loss)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{name} は数である必要があります")
        if not math.isfinite(value):
            raise ValueError(f"{name} は有限な数である必要があります")

    # 教師の割合を求め、生徒の割合は残りとして重み付けする
    teacher_share = mix_weight(step, total_steps, teacher_first=True)
    return float(teacher_share * teacher_loss + (1.0 - teacher_share) * student_loss)
