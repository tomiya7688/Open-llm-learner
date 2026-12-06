package cli

import (
	"strings"
	"testing"

	"github.com/tomiya7688/open-llm-learner/core/internal/bench"
)

// {"責務":{"TestModWarningOnlyWhenRecordedAndDifferent":"MODの注意は、両方に記録があって違う時だけ出すことを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestModWarningOnlyWhenRecordedAndDifferent(t *testing.T) {
	a := bench.Report{Mod: "official.llm"}
	if ModWarning(a, bench.Report{Mod: "official.llm"}) != "" {
		t.Fatal("同じMODで注意を出しています")
	}
	if ModWarning(a, bench.Report{}) != "" {
		t.Fatal("記録の無い結果で注意を出しています")
	}
	if w := ModWarning(a, bench.Report{Mod: "user.llm"}); !strings.Contains(w, "答えたMOD") {
		t.Fatalf("違うMODの注意がありません: %q", w)
	}
	if w := ModWarning(bench.Report{JudgeMod: "x"}, bench.Report{JudgeMod: "y"}); !strings.Contains(w, "判定のMOD") {
		t.Fatalf("判定MODの注意がありません: %q", w)
	}
}

// {"責務":{"TestModWarningOnDigestDifference":"同じMOD id でも digest（中身）が違えば注意を出し、同じ・記録なしでは出さないことを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestModWarningOnDigestDifference(t *testing.T) {
	a := bench.Report{Mod: "official.llm", ModDigest: "sha-1"}
	if ModWarning(a, bench.Report{Mod: "official.llm", ModDigest: "sha-1"}) != "" {
		t.Fatal("同じ digest で注意を出しています")
	}
	if ModWarning(a, bench.Report{Mod: "official.llm"}) != "" {
		t.Fatal("digest の記録が無い結果で注意を出しています")
	}
	if w := ModWarning(a, bench.Report{Mod: "official.llm", ModDigest: "sha-2"}); !strings.Contains(w, "digest") {
		t.Fatalf("digest の違いの注意がありません: %q", w)
	}
}

// {"責務":{"TestModWarningPriorityAndPartialRecords":"MOD の id の違いが digest の違いより先に出ること、一方だけの記録では注意を出さないことを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestModWarningPriorityAndPartialRecords(t *testing.T) {
	// 判定の id が違えば、digest が違っても id の注意を出す
	w := ModWarning(bench.Report{JudgeMod: "a", JudgeDigest: "x"}, bench.Report{JudgeMod: "b", JudgeDigest: "y"})
	if !strings.Contains(w, "判定のMODが違います") {
		t.Fatalf("判定の id の注意が先に出ていません: %q", w)
	}
	// 判定の digest だけの違い
	if w := ModWarning(bench.Report{JudgeMod: "a", JudgeDigest: "x"}, bench.Report{JudgeMod: "a", JudgeDigest: "y"}); !strings.Contains(w, "判定のMODの中身") {
		t.Fatalf("判定の digest の注意がありません: %q", w)
	}
	// 一方だけ digest があれば注意を出さない
	if ModWarning(bench.Report{ModDigest: "x"}, bench.Report{}) != "" {
		t.Fatal("一方だけの digest で注意を出しています")
	}
}
