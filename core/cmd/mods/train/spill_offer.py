# 退避の提案の表示と、利用者の選択（はい・いいえ・あとで）の記録（U949・候補 M2）。退避は自動では行わず、利用者が「はい」を選んだ時だけ既存の退避の設定を有効にする。
# {"責務":{"module":"資源が足りない時に退避を提案する（何も変えない）と、選択を検査して記録し、はい の時だけ spill.open_spill で確かめた退避の設定を返す"},
#  "処理":["offer: 資源の不足と退避先の空きから、提案の有無と文言を返す","record_choice: 選択を検査し、成果物のフォルダに記録を残す。はい の時だけ退避の設定を有効にする"],
#  "副作用":{"ファイル":"record_choice が記録ファイル（spill_offer.json）を原子的に書く。offer は何も書かない"}}
import datetime
import os

import atomic_io
import spill
import user_profile

CHOICES = ("はい", "いいえ", "あとで")  # 利用者の選択。これ以外は拒否する
RECORD_NAME = "spill_offer.json"  # 記録のファイル名。既存の成果物のフォルダ（out_dir）に置く。新しい保存場所は作らない


# {"責務":{"SpillOfferError":"選択の誤り・提案が無いのに はい を選んだ・記録できない時を表す例外（黙って捨てない）"}}
class SpillOfferError(ValueError):
    pass


# {"責務":{"offer":"資源が足りず、退避先に空きがある時だけ、退避の提案と文言を返す。設定は変えない"},
#  "処理":["need_bytes が 1 以上（資源が足りない）でなければ提案しない","退避先の場所が空なら提案しない","user_profile.spill_default で空きを判定し、足りなければ提案しない（空きが無い時も含む）","提案する時は文言と上限の目安を返す"],
#  "引数":{"resource_state":"機器の資源の状態の辞書（need_bytes は不足の概算バイト数）","spill_dir":"退避先のフォルダ（空文字は提案しない）","spill_free_bytes":"退避先の空きバイト数（読めない時は None）"},
#  "戻り値":{"result":"offer（真偽）・text（提案の文言。提案しない時は空）・spill_dir・limit_bytes（提案しない時は 0）・reason"},
#  "副作用":"なし（空きを読んだ結果を返すだけ）"}
def offer(resource_state, spill_dir, spill_free_bytes):
    need = resource_state.get("need_bytes") if isinstance(resource_state, dict) else None
    if isinstance(need, bool) or not isinstance(need, int) or need <= 0:
        return _no_offer(spill_dir, "資源は足りているため、退避は提案しません")
    if not isinstance(spill_dir, str) or spill_dir == "":
        return _no_offer(spill_dir, "退避先が指定されていないため、退避は提案しません")
    rule = user_profile.spill_default(spill_free_bytes)
    if not rule["suggest"]:
        return _no_offer(spill_dir, rule["reason"])
    text = (f"メモリ（VRAM・RAM）が足りないため、退避を提案します（約 {need} バイト）。"
            "退避すると大幅に遅くなります。有効にするかどうかは、利用者が選んでください。")
    return {"offer": True, "text": text, "reason": "", "spill_dir": spill_dir, "limit_bytes": rule["limit_bytes"]}


# {"責務":{"_no_offer":"提案しない時の戻り値を作る"},
#  "引数":{"spill_dir":"退避先のフォルダ","reason":"提案しない理由"},
#  "戻り値":{"result":"offer が偽の辞書（limit_bytes は 0）"},"副作用":"なし"}
def _no_offer(spill_dir, reason):
    return {"offer": False, "text": "", "reason": reason, "spill_dir": spill_dir if isinstance(spill_dir, str) else "", "limit_bytes": 0}


# {"責務":{"record_choice":"利用者の選択を検査して記録し、はい の時だけ既存の退避の設定を有効にする（op: spill_choice の本体）"},
#  "処理":["選択が はい・いいえ・あとで のどれかを検査する（それ以外は拒否）","記録先（成果物のフォルダ）が有ることを確かめる","はい の時は、提案が有ることを確かめ、spill.open_spill で退避先を開けるか確かめて閉じる","記録を原子的に書いてから、結果を返す"],
#  "引数":{"choice":"はい・いいえ・あとで のどれか","record_dir":"記録を置く成果物のフォルダ（既存のフォルダ）","cfg":"学習の設定の辞書","offered":"offer の戻り値（その時の提案）"},
#  "戻り値":{"result":"choice・enabled（真は はい の時だけ）・cfg（はい の時だけ spill_dir と spill_limit_bytes を入れた辞書）・warnings"},
#  "副作用":{"ファイル":"record_dir の spill_offer.json を原子的に書く。はい の時は退避先に確認用のサブフォルダを作って消す"},
#  "エラー":{"SpillOfferError":"選択の誤り・記録先の無い時・提案が無いのに はい を選んだ時","SpillError":"退避先が使えない・上限が空きを超える時（spill.open_spill の拒否をそのまま返す）"}}
def record_choice(choice, record_dir, cfg, offered):
    if not isinstance(choice, str) or choice not in CHOICES:
        raise SpillOfferError("選択は はい・いいえ・あとで のどれかにしてください")
    if not isinstance(record_dir, str) or not os.path.isdir(record_dir):
        raise SpillOfferError("選択を記録する成果物のフォルダがありません")
    enabled = choice == "はい"
    new_cfg = dict(cfg)
    warnings = []
    if enabled:
        if not isinstance(offered, dict) or offered.get("offer") is not True:
            raise SpillOfferError("退避は提案されていないため、有効にできません")
        new_cfg["spill_dir"] = offered["spill_dir"]
        new_cfg["spill_limit_bytes"] = offered["limit_bytes"]
        area, warnings = spill.open_spill(new_cfg)  # 既存の仕組みで確かめる。使えない時は SpillError か警告
        if area is None:
            raise SpillOfferError("退避先を有効にできません: " + "; ".join(warnings))
        area.cleanup()
    record = {"choice": choice, "enabled": enabled,
              "time": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    atomic_io.atomic_write_json(os.path.join(record_dir, RECORD_NAME), record, ensure_ascii=False, indent=2)
    return {"choice": choice, "enabled": enabled, "cfg": new_cfg if enabled else dict(cfg), "warnings": warnings}
