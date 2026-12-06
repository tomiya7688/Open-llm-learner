package cli

import (
	"fmt"

	"github.com/tomiya7688/open-llm-learner/core/internal/bench"
	"github.com/tomiya7688/open-llm-learner/core/internal/project"
)

// {"責務":{"modsForRun":"今回の実行で使う MOD（答えと判定）の id と要約を、project.json から集める（再開の確認と結果の記録に同じ値を使う）"},
//
//	"処理":["答えの MOD の id と要約を入れる","判定を使う時だけ、判定の MOD の id と要約を入れる"],
//	"引数":{"p":"プロジェクト","bindMod":"能力に束縛された MOD の id","judgeMod":"判定の能力に束縛された MOD の id","usesJudge":"判定を使うか"},
//	"戻り値":{"mods":"今回の実行の MOD"}}
func modsForRun(p *project.Project, bindMod, judgeMod string, usesJudge bool) resumeMods {
	m := resumeMods{Mod: bindMod, Digest: modRefOf(p, bindMod).Digest, UsesJudge: usesJudge}
	if usesJudge {
		m.JudgeMod = judgeMod
		m.JudgeDigest = modRefOf(p, judgeMod).Digest
	}
	return m
}

// {"責務":{"recordMods":"結果に、答えと判定に使った MOD の id・版・要約を書く（後で比べる・再開する時の確認に使う）"},
//
//	"処理":["答えの MOD の id・版・要約を書く","判定を使う時だけ、判定の MOD の id と要約を書く"],
//	"引数":{"r":"書く先の結果","p":"プロジェクト","bindMod":"能力に束縛された MOD の id","judgeMod":"判定の MOD の id","usesJudge":"判定を使うか"}}
func recordMods(r *bench.Report, p *project.Project, bindMod, judgeMod string, usesJudge bool) {
	ref := modRefOf(p, bindMod)
	r.Mod = bindMod
	r.ModVersion, r.ModDigest = ref.Version, ref.Digest
	if usesJudge {
		r.JudgeMod = judgeMod
		r.JudgeDigest = modRefOf(p, judgeMod).Digest
	}
}

// {"責務":{"digestNotices":"要約（digest）が無い MOD、または project.json に無い MOD を、実行前の注意として返す（中身の変化は確かめられないことを知らせる）"},
//
//	"処理":["答えの MOD を調べ、登録が無ければ登録の注意だけを入れる（要約の注意は出さない）。登録があり要約が無ければ要約の注意を入れる","判定を使う時は、判定の MOD も同じ順で調べる","判定の MOD が答えの MOD と同じ id なら、判定側の注意は出さず、1行の注意に「MOD（答えと判定）」と表示する（同じ注意の二重表示を防ぐ）"],
//	"引数":{"p":"プロジェクト","m":"今回の実行の MOD"},
//	"戻り値":{"lines":"注意の行（無ければ空）"},
//	"補足":"要約が無い MOD は、途中結果の再開でも中身の変化を確かめられない（設計書 ベンチ v1 草案 を参照）"}
func digestNotices(p *project.Project, m resumeMods) []string {
	var lines []string
	label := "MOD"
	if m.UsesJudge && m.JudgeMod == m.Mod {
		// 答えと判定が同じ MOD なら、1行で両方に使われることを示す
		label = "MOD（答えと判定）"
	}
	lines = append(lines, modNotice(p, label, m.Mod, m.Digest)...)
	if m.UsesJudge && m.JudgeMod != m.Mod {
		lines = append(lines, modNotice(p, "判定の MOD", m.JudgeMod, m.JudgeDigest)...)
	}
	return lines
}

// {"責務":{"modNotice":"1つの MOD について、登録が無い・要約が無い時の注意を返す（登録が無い時は登録の注意だけを返す）"},
//
//	"引数":{"p":"プロジェクト","label":"表示名（MOD や判定の MOD）","id":"MOD の id","digest":"要約"},
//	"戻り値":{"lines":"注意の行（問題が無ければ空）"}}
func modNotice(p *project.Project, label, id, digest string) []string {
	if !modRegistered(p, id) {
		return []string{fmt.Sprintf("注意: %s %s は project.json の mods に登録されていないため、要約を確かめられません。project.json の mods に登録してください", label, id)}
	}
	if digest == "" {
		return []string{fmt.Sprintf("注意: %s %s に要約（digest）が宣言されていないため、中身の変化は確かめられません", label, id)}
	}
	return nil
}

// {"責務":{"modRegistered":"project.json の mods に、その id の MOD が登録されているかを返す"},
//
//	"引数":{"p":"プロジェクト","id":"MOD の id"},
//	"戻り値":{"ok":"登録されていれば true"}}
func modRegistered(p *project.Project, id string) bool {
	for _, ref := range p.Mods {
		if ref.ID == id {
			return true
		}
	}
	return false
}

// {"責務":{"anyHasJudgeCase":"定義のどれかが judge の問題を含むかを返す（判定の能力を使うかの判定に使う）"},
//
//	"引数":{"suites":"定義の一覧"},
//	"戻り値":{"ok":"judge の問題が1つでもあれば true"}}
func anyHasJudgeCase(suites []bench.Suite) bool {
	for _, s := range suites {
		if hasJudgeCase(s) {
			return true
		}
	}
	return false
}
