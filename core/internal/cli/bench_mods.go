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

// {"責務":{"digestNotices":"要約（digest）を宣言していない MOD を、実行前の注意として返す（中身の変化は確かめられないことを知らせる）"},
//
//	"処理":["答えの MOD に要約が無ければ注意を入れる","判定を使い判定の MOD に要約が無ければ注意を入れる"],
//	"引数":{"m":"今回の実行の MOD"},
//	"戻り値":{"lines":"注意の行（無ければ空）"},
//	"補足":"要約が無い MOD は、途中結果の再開でも中身の変化を確かめられない（設計書 ベンチ v1 草案 を参照）"}
func digestNotices(m resumeMods) []string {
	var lines []string
	if m.Digest == "" {
		lines = append(lines, fmt.Sprintf("注意: MOD %s に要約（digest）が宣言されていないため、中身の変化は確かめられません", m.Mod))
	}
	if m.UsesJudge && m.JudgeDigest == "" {
		lines = append(lines, fmt.Sprintf("注意: 判定の MOD %s に要約（digest）が宣言されていないため、中身の変化は確かめられません", m.JudgeMod))
	}
	return lines
}
