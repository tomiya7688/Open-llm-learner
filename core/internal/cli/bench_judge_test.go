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
