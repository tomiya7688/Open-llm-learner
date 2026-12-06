package cli

import (
	"fmt"

	"github.com/tomiya7688/open-llm-learner/core/internal/bench"
	"github.com/tomiya7688/open-llm-learner/core/internal/project"
)

// {"責務":{"hasJudgeCase":"定義に、判定用のモデルで採点する問題（judge）があるかを調べる"},
//
//	"引数":{"s":"問題集"},"戻り値":{"ok":"judge の問題が1つでもあれば true"}}
func hasJudgeCase(s bench.Suite) bool {
	for _, c := range s.Cases {
		if c.Expect.Type == bench.ExpectJudge {
			return true
		}
	}
	return false
}

// {"責務":{"judgeCapabilityFor":"定義に judge の問題があれば判定の能力名を、無ければ空を返す（判定の能力を呼ばせないため）"},
//
//	"引数":{"s":"問題集","capability":"判定の能力名"},"戻り値":{"name":"判定の能力名（judge の問題が無ければ空）"}}
func judgeCapabilityFor(s bench.Suite, capability string) string {
	if hasJudgeCase(s) {
		return capability
	}
	return ""
}

// {"責務":{"ModWarnings":"2つの結果で答えたMOD（または判定のMOD）が違う時、比べ方に注意する行を全て返す"},
//
//	"処理":["判定のMOD（id）の違いを見る","答えたMODの中身（digest）の違いを見る（id が同じ時）","判定のMODの中身（digest）の違いを見る（id が同じ時）","記録が両方に無い項目は見ない"],
//	"引数":{"a":"1つ目の結果","b":"2つ目の結果"},"戻り値":{"lines":"注意の文の一覧（無ければ空）"}}
func ModWarnings(a, b bench.Report) []string {
	var lines []string
	if a.Mod != "" && b.Mod != "" && a.Mod != b.Mod {
		lines = append(lines, "注意: 答えたMODが違います（"+a.Mod+" と "+b.Mod+"）")
	}
	if a.JudgeMod != "" && b.JudgeMod != "" && a.JudgeMod != b.JudgeMod {
		lines = append(lines, "注意: 判定のMODが違います（"+a.JudgeMod+" と "+b.JudgeMod+"）")
	}
	if a.ModDigest != "" && b.ModDigest != "" && a.ModDigest != b.ModDigest {
		lines = append(lines, "注意: 答えたMODの中身（digest）が違います（id は同じ）")
	}
	if a.JudgeDigest != "" && b.JudgeDigest != "" && a.JudgeDigest != b.JudgeDigest {
		lines = append(lines, "注意: 判定のMODの中身（digest）が違います（id は同じ）")
	}
	return lines
}

// {"責務":{"checkResumeMods":"途中結果と今の MOD（id と digest）が一致するかを確かめ、違えば再開を止める"},
//
//	"処理":["答えたMOD の id が記録と違えば止める","答えたMOD の digest が記録と違えば止める（記録が無い途中結果は、今 digest があれば止める）","判定を使う定義では、判定のMOD の id と digest を同じように確かめる"],
//	"引数":{"r":"途中結果","bindMod":"今の答えたMOD の id","modDigest":"今の答えたMOD の digest","judgeMod":"今の判定のMOD の id","judgeDigest":"今の判定のMOD の digest","usesJudge":"定義に judge の問題があるか"},
//	"エラー":{"error":"id または digest が違う、または記録が無い時"}}
func checkResumeMods(r bench.Report, bindMod, modDigest, judgeMod, judgeDigest string, usesJudge bool) error {
	if r.Mod != "" && r.Mod != bindMod {
		return fmt.Errorf("途中結果は MOD %s の答えです。今の MOD %s と違うので再開しません", r.Mod, bindMod)
	}
	if r.ModDigest != modDigest && (r.ModDigest != "" || modDigest != "") {
		return fmt.Errorf("途中結果の MOD %s は、中身（digest）が今と違う、または記録が無いため、再開しません", bindMod)
	}
	if !usesJudge {
		return nil
	}
	if r.JudgeMod != "" && r.JudgeMod != judgeMod {
		return fmt.Errorf("途中結果は判定の MOD %s です。今の判定の MOD %s と違うので再開しません", r.JudgeMod, judgeMod)
	}
	if r.JudgeDigest != judgeDigest && (r.JudgeDigest != "" || judgeDigest != "") {
		return fmt.Errorf("途中結果の判定の MOD %s は、中身（digest）が今と違う、または記録が無いため、再開しません", judgeMod)
	}
	return nil
}

// {"責務":{"modRefOf":"Projectに記録されたMODの版と要約を、id で探す（無ければ空）"},
//
//	"処理":["Mods を id で探す","見つかればその記録を返す"],
//	"引数":{"p":"Project","id":"MODのid"},"戻り値":{"ref":"MODの記録（無ければ空）"}}
func modRefOf(p *project.Project, id string) project.ModRef {
	for _, m := range p.Mods {
		if m.ID == id {
			return m
		}
	}
	return project.ModRef{}
}
