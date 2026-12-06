package main

import (
	"bytes"
	"crypto/sha256"
	"encoding/json"
	"fmt"
	"net/url"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/spik3r/clanker-foundry/modeling/lifecycle/acceptanceauthor"
)

func TestEscapeAndEvidenceStatus(t *testing.T) {
	h := strings.Repeat("a", 64)
	p := page{evidence: evidence{
		FormatVersion: "foundry-review-evidence/v1", Title: "<script>alert(1)</script>", Baseline: revision{"base", h}, Candidate: revision{"head", h},
		Requirements: []requirement{{"UR-101", "No linked case", "trace.json", "unlinked"}},
		Scenarios:    []scenario{{ID: "case", Title: "Case", Given: "Draft", When: "Prepare", Then: "Refuse", Expected: "refused", Status: "stale", Source: "suite.json"}},
	}}
	x, e := render(p)
	if e != nil {
		t.Fatal(e)
	}
	y, e := render(p)
	if e != nil || !bytes.Equal(x, y) {
		t.Fatal("render is not deterministic", e)
	}
	if bytes.Contains(x, []byte("<script>")) || !bytes.Contains(x, []byte("&lt;script&gt;")) || !bytes.Contains(x, []byte("UR-101 · unlinked")) {
		t.Fatal("review boundary lost")
	}
	p.Scenarios[0].Observed = "forged outcome"
	if _, e := render(p); e == nil {
		t.Fatal("stale evidence accepted with outcome")
	}
	p.Scenarios[0].Observed = ""
	p.Scenarios[0].RequirementIDs = []string{"UR-101"}
	if _, e := render(p); e == nil {
		t.Fatal("undeclared linkage accepted")
	}
}

func TestConsumerPacketLabelsReportedOutcomes(t *testing.T) {
	h := strings.Repeat("a", 64)
	candidate := revision{"head", h}
	packet := evidence{
		FormatVersion: "foundry-review-evidence/v1", Title: "Consumer review",
		Baseline: revision{"base", h}, Candidate: candidate, ObservationRevision: &candidate,
		ScenarioSuite: &source{"https://example.invalid/suite", h},
		Changes:       []change{}, Requirements: []requirement{},
	}
	path := filepath.Join(t.TempDir(), "consumer.json")
	renderPacket := func(packet evidence) ([]byte, error) {
		t.Helper()
		if err := os.WriteFile(path, []byte(toJSON(packet)), 0600); err != nil {
			t.Fatal(err)
		}
		return run([]string{path})
	}
	for _, tc := range []struct{ status, observed, heading, summary string }{
		// A caller-reported result is not recomputed by comparing literal prose.
		{"matching", "Caller says check passed", "Case · reported matching", "Reported observation · matching"},
		{"divergent", "Browser check failed", "Case · reported divergent", "Reported observation · divergent"},
		{"not-run", "", "Case · not-run", "No bound observation: not-run."},
		{"stale", "", "Case · stale", "No bound observation: stale."},
	} {
		t.Run(tc.status, func(t *testing.T) {
			packet.Scenarios = []scenario{{
				ID: "case", Title: "Case", Given: "A build", When: "Open it", Then: "Link visible",
				Expected: "Link is visible", Observed: tc.observed, Status: tc.status, Source: "suite.json",
			}}
			html, err := renderPacket(packet)
			if err != nil {
				t.Fatal(err)
			}
			for _, want := range []string{tc.heading, tc.summary, "Expected (literal)", "Link is visible",
				"Revision labels and digests are declared by the caller.", "The caller reports scenario outcomes.",
				"does not verify the reported digests against external files, verify a consumer receipt, or run the consumer's tests.",
				"Reported suite:", "Reported observation revision:"} {
				if !bytes.Contains(html, []byte(want)) {
					t.Errorf("consumer review omitted %q", want)
				}
			}
			if tc.observed != "" && !bytes.Contains(html, []byte(tc.observed)) {
				t.Errorf("consumer review omitted observation %q", tc.observed)
			}
			if tc.observed == "" && bytes.Contains(html, []byte("Reported observation ·")) {
				t.Error("consumer review displayed an observation where none was supplied")
			}
			for _, unwanted := range []string{"Native evidence", "Independent suite:", `href="https://example.invalid/suite"`} {
				if bytes.Contains(html, []byte(unwanted)) {
					t.Errorf("consumer review unexpectedly includes %q", unwanted)
				}
			}
		})
	}

	packet.Scenarios[0].Status, packet.Scenarios[0].Observed = "matching", "Caller says check passed"
	unbound := packet
	unbound.ScenarioSuite = nil
	if html, err := renderPacket(unbound); err == nil || len(html) != 0 || err.Error() != "executed evidence lacks revision or suite binding" {
		t.Fatalf("unbound result was not rejected without HTML: %v", err)
	}
	wrongRevision := packet
	wrongRevision.ObservationRevision = &revision{"old", strings.Repeat("b", 64)}
	if html, err := renderPacket(wrongRevision); err == nil || len(html) != 0 || err.Error() != "observation revision differs from candidate" {
		t.Fatalf("wrong revision was not rejected without HTML: %v", err)
	}
}

func TestNativeReceiptBinding(t *testing.T) {
	t.Chdir("../..")
	before, err := loadDemo(1)
	if err != nil {
		t.Fatal(err)
	}
	report, err := acceptanceauthor.Check([]byte(before.Manifest), []byte(before.Model), []byte(before.Suite), "replay")
	if err != nil || report.Replay != "matched" || report.ScenarioDigest == nil {
		t.Fatalf("baseline replay: %v, %v", report.Replay, err)
	}
	original := *report.ScenarioDigest
	var suite literal
	if err := json.Unmarshal([]byte(before.Suite), &suite); err != nil {
		t.Fatal(err)
	}
	path := filepath.Join(t.TempDir(), "replay.json")
	write := func() {
		t.Helper()
		if err := os.WriteFile(path, []byte(toJSON(report)), 0600); err != nil {
			t.Fatal(err)
		}
	}
	write()
	got, err := observations(before, suite, original, path)
	if err != nil || len(got) != 3 {
		t.Fatalf("valid replay: %v, %v", got, err)
	}
	if _, err := observations(before, suite, strings.Repeat("0", 64), path); err == nil {
		t.Fatal("receipt accepted with digest unrelated to native suite diff")
	}
	after, err := loadDemo(2)
	if err != nil {
		t.Fatal(err)
	}
	if err := json.Unmarshal([]byte(after.Suite), &suite); err != nil {
		t.Fatal(err)
	}
	got, err = observations(after, suite, original, path)
	if err != nil || len(got) != 3 {
		t.Fatalf("mixed revision: %v, %v", got, err)
	}
	for _, row := range got {
		if row.status != "stale" || row.body != "" {
			t.Fatalf("mixed revision exposed an observation: %+v", row)
		}
	}
}

func TestTutorialRenders(t *testing.T) {
	t.Chdir("../..")
	html, err := tutorial(nil, appearance{})
	if err != nil {
		t.Fatal(err)
	}
	for _, want := range []string{"UR-101 · unlinked", "G_actor", "not-run", "Baseline process projection", "Candidate process projection", "Native evidence"} {
		if !bytes.Contains(html, []byte(want)) {
			t.Errorf("tutorial omitted %q", want)
		}
	}
	if bytes.Contains(html, []byte("The caller reports scenario outcomes.")) {
		t.Fatal("native tutorial was presented as a consumer packet")
	}
	doc := string(html)
	_, requirement, found := strings.Cut(doc, `<p id="req-UR-101">`)
	requirement, _, closed := strings.Cut(requirement, "</p>")
	if !found || !closed || !strings.Contains(requirement, "No acceptance case is linked") {
		t.Fatalf("UR-101 paragraph omitted the unlinked acceptance status: %q", requirement)
	}
	if strings.Contains(requirement, "Q_case_link") {
		t.Errorf("UR-101 paragraph asserted intake question status: %q", requirement)
	}
	_, native, found := strings.Cut(doc, "<details><summary>Native v3 revision check (validation only; replay not run)</summary>")
	native, _, closed = strings.Cut(native, "</details>")
	if !found || !closed || !strings.Contains(native, "Q_case_link") {
		t.Error("native v3 revision check omitted the stock intake question")
	}
	for _, version := range []string{"v1", "v2"} {
		for _, id := range []string{"blank_actor.blank_prepare", "named_actor.named_prepare", "unknown_command.unknown_step"} {
			assertScenarioLink(t, html, version+"."+id)
		}
	}
}

func assertScenarioLink(t *testing.T, html []byte, id string) {
	t.Helper()
	target := "scenario-" + id
	attr := `id="` + target + `"`
	doc := string(html)
	if strings.Count(doc, attr) != 1 {
		t.Fatalf("expected exactly one target for %q", id)
	}
	_, row, ok := strings.Cut(doc, `<article `+attr+`>`)
	if !ok {
		t.Fatalf("target for %q is not a scenario article", id)
	}
	row, _, _ = strings.Cut(row, "</article>")
	prefix, _, ok := strings.Cut(row, `" aria-label="Link to scenario `+id+`">Link to scenario</a>`)
	if !ok {
		t.Fatalf("missing accessible link in scenario %q", id)
	}
	i := strings.LastIndex(prefix, `<a href="`)
	if i == -1 {
		t.Fatalf("link for %q has no href", id)
	}
	href := prefix[i+len(`<a href="`):]
	u, err := url.Parse(href)
	if err != nil || !strings.HasPrefix(href, "#") || u.Fragment != target {
		t.Fatalf("link for %q does not resolve locally: %q (%v)", id, href, err)
	}
}

func TestConsumerScenarioLinkWithPunctuation(t *testing.T) {
	const id = "R:1.case-2"
	h := strings.Repeat("a", 64)
	packet := evidence{
		FormatVersion: "foundry-review-evidence/v1", Title: "Local case",
		Baseline: revision{"before", h}, Candidate: revision{"after", h},
		Changes:      []change{{ID: id, Statement: "Synthetic change", Source: "brief.md"}},
		Requirements: []requirement{{ID: id, Statement: "Synthetic requirement", Source: "brief.md", Status: "linked"}},
		Scenarios: []scenario{{
			ID: id, Title: "Case", Given: "Draft", When: "Prepare", Then: "Refuse", Expected: "refused",
			Status: "not-run", Source: "suite.json", ChangeIDs: []string{id}, RequirementIDs: []string{id},
		}},
	}
	path := filepath.Join(t.TempDir(), "consumer.json")
	renderPacket := func() ([]byte, error) {
		t.Helper()
		if err := os.WriteFile(path, []byte(toJSON(packet)), 0600); err != nil {
			t.Fatal(err)
		}
		return run([]string{path})
	}
	html, err := renderPacket()
	if err != nil {
		t.Fatal(err)
	}
	assertScenarioLink(t, html, id)
	for _, prefix := range []string{"change-", "req-"} {
		if bytes.Count(html, []byte(`id="`+prefix+id+`"`)) != 1 {
			t.Fatalf("scenario suffix interferes with %s target", prefix)
		}
	}
	packet.Scenarios = append(packet.Scenarios, packet.Scenarios[0])
	if html, err := renderPacket(); err == nil || len(html) != 0 {
		t.Fatal("duplicate scenario ID emitted HTML")
	}
}

func TestRejectsDuplicateRequirementIDs(t *testing.T) {
	h := strings.Repeat("a", 64)
	for _, tc := range []struct{ first, second string }{
		{"unlinked", "linked"},
		{"unlinked", "unlinked"},
		{"linked", "unlinked"},
		{"linked", "linked"},
	} {
		t.Run(tc.first+"-"+tc.second, func(t *testing.T) {
			p := page{evidence: evidence{
				FormatVersion: "foundry-review-evidence/v1", Title: "Duplicate requirements",
				Baseline: revision{"base", h}, Candidate: revision{"head", h},
				Requirements: []requirement{
					{"UR-101", "First", "trace.json", tc.first},
					{"UR-101", "Second", "trace.json", tc.second},
				},
			}}
			if tc.second == "linked" {
				p.Scenarios = []scenario{{
					ID: "case", Title: "Case", Given: "Draft", When: "Prepare", Then: "Refuse",
					Expected: "refused", Status: "not-run", Source: "suite.json",
					RequirementIDs: []string{"UR-101"},
				}}
			}
			if _, err := render(p); err == nil || err.Error() != `invalid requirement "UR-101"` {
				t.Fatalf("expected duplicate requirement rejection, got %v", err)
			}
		})
	}
}

func TestReportEmbedsPinnedTheme(t *testing.T) {
	const expected = "2265fdbee433afa1a46f4bb205ee11bf16780083e58fdf2a15a02de96f458e91"
	if got := fmt.Sprintf("%x", sha256.Sum256([]byte(tesseraeTokens))); got != expected {
		t.Fatalf("Tesserae token pin differs: %s", got)
	}
	// Use the renderer directly: the tutorial CLI runs from the module root.
	h := strings.Repeat("a", 64)
	b, err := render(page{evidence: evidence{
		FormatVersion: "foundry-review-evidence/v1", Title: "Theme check",
		Baseline: revision{"base", h}, Candidate: revision{"head", h},
	}})
	if err != nil {
		t.Fatal(err)
	}
	for _, fragment := range []string{`data-theme="slate" data-mode="auto"`, tesseraeTokens, "/*\n" + tesseraeLicense + "*/", "Copyright (c) 2026 Kai", "Permission is hereby granted", "color:var(--ts-text)", "default-src 'none'"} {
		if !bytes.Contains(b, []byte(fragment)) {
			t.Errorf("theme fragment missing: %q", fragment)
		}
	}
	if bytes.Contains(b, []byte("<script")) || bytes.Contains(b, []byte("<link")) {
		t.Fatal("report now contains a script or external stylesheet element")
	}
}

func TestAppearanceFlags(t *testing.T) {
	t.Chdir("../..")
	h := strings.Repeat("a", 64)
	packet := evidence{FormatVersion: "foundry-review-evidence/v1", Title: "Theme check",
		Baseline: revision{"base", h}, Candidate: revision{"head", h},
		Changes: []change{}, Requirements: []requirement{}, Scenarios: []scenario{}}
	path := filepath.Join(t.TempDir(), "evidence.json")
	b, err := json.Marshal(packet)
	if err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(path, b, 0600); err != nil {
		t.Fatal(err)
	}
	for _, input := range []string{"--tutorial", path} {
		for _, choice := range []appearance{{"slate", "auto"}, {"sand", "light"}, {"slate", "dark"}} {
			args := []string{"--theme", choice.Theme, "--mode", choice.Mode, input}
			html, err := run(args)
			want := fmt.Sprintf(`data-theme="%s" data-mode="%s"`, choice.Theme, choice.Mode)
			if err != nil || !bytes.Contains(html, []byte(want)) {
				t.Errorf("appearance %v via %q: expected %q, err=%v", choice, input, want, err)
			}
		}
	}
	for _, args := range [][]string{{"--theme"}, {"--theme", "example", path}, {"--mode", "x", path},
		{"--mode", "dark", "--mode", "light", path}, {"--theme", "sand", "--theme", "slate", path}} {
		if html, err := run(args); err == nil || len(html) != 0 {
			t.Errorf("invalid appearance %q: expected refusal with no report", args)
		}
	}
}

func TestProcessDetailsReflectEachRevision(t *testing.T) {
	t.Chdir("../..")
	report, err := run([]string{"--tutorial"})
	if err != nil {
		t.Fatal(err)
	}
	details := strings.Split(string(report), `<details class="process-text">`)
	if len(details) != 3 {
		t.Fatalf("expected baseline and candidate text, got %d", len(details)-1)
	}
	for i, section := range details[1:] {
		process, _, _ := strings.Cut(section, "</details>")
		_, prepare, ok := strings.Cut(process, "<h4><code>T_prepare</code></h4>")
		if !ok {
			t.Fatal("prepare transition missing")
		}
		prepare, _, _ = strings.Cut(prepare, "</section>")
		for _, fragment := range []string{
			"<dt>From</dt><dd><code>Draft</code></dd>",
			"<dt>Trigger</dt><dd><code>prepare</code></dd>",
			"<dt>To</dt><dd><code>Ready</code></dd>",
			"<ol><li><code>set_state</code></li><li><code>increment_revision</code></li></ol>",
		} {
			if !strings.Contains(prepare, fragment) {
				t.Errorf("revision %d lacks %q", i, fragment)
			}
		}
		hasActor := strings.Contains(prepare, "<code>G_actor: nonempty(command.actor)</code> (requirement: <code>R_actor</code>)")
		if hasActor != (i == 1) {
			t.Errorf("revision %d prepare guard: observed G_actor=%v", i, hasActor)
		}
	}
	again, err := run([]string{"--tutorial"})
	if err != nil || !bytes.Equal(report, again) {
		t.Fatal("repeated tutorial is not byte-identical", err)
	}
}

func TestTutorialNativeFailStop(t *testing.T) {
	t.Chdir("../..")
	before, err := loadDemo(1)
	if err != nil {
		t.Fatal(err)
	}
	full, err := acceptanceauthor.Check([]byte(before.Manifest), []byte(before.Model), []byte(before.Suite), "replay")
	if err != nil || full.Replay != "matched" {
		t.Fatalf("baseline replay: %s, %v", full.Replay, err)
	}
	path := filepath.Join(t.TempDir(), "receipt.json")
	for _, tc := range []struct {
		name   string
		prefix int
		change string
	}{
		{"first_mismatch", 1, ""},
		{"matched_prefix_then_mismatch", 2, ""},
		{"truncated_matching", 2, "truncated"},
		{"entries_after_mismatch", 2, "extra"},
		{"reordered_prefix", 2, "reorder"},
		{"impossible_completion_count", 2, "count"},
		{"mismatch_marked_as_matching", 2, "comparison"},
		{"invalid_difference", 2, "difference"},
		{"scalar_task", 1, "scalar"},
		{"extra_task_member", 1, "extra_member"},
		{"mistyped_task_revision", 1, "numeric_revision"},
		{"absent_task", 1, "absent_task"},
		{"reasonless_refusal", 3, "reasonless"},
	} {
		t.Run(tc.name, func(t *testing.T) {
			var raw map[string]any
			if err := json.Unmarshal(full.ScenarioReport, &raw); err != nil {
				t.Fatal(err)
			}
			all := raw["entries"].([]any)
			entries := all[:tc.prefix]
			receipt := full
			if tc.change != "truncated" {
				raw["matched"] = false
				receipt.Replay = "mismatched"
				fail := entries[tc.prefix-1].(map[string]any)
				actual := fail["actual"].(map[string]any)
				field := "task"
				switch tc.change {
				case "scalar":
					actual["task"] = 7
				case "extra_member":
					actual["task"].(map[string]any)["unexpected"] = true
				case "numeric_revision":
					actual["task"].(map[string]any)["revision"] = 1
				case "absent_task":
					delete(actual, "task")
				case "reasonless":
					// A bad reducer result can still be a well-formed observation.
					actual["refusals"] = []string{}
					field = "refusals"
				default:
					actual["task"].(map[string]any)["outcome"] = "Unexpected outcome"
				}
				fail["matched"] = false
				fail["differences"] = []string{field}
				raw["casesCompleted"] = tc.prefix - 1
			} else {
				raw["casesCompleted"] = tc.prefix
			}
			switch tc.change {
			case "extra":
				entries = all
			case "reorder":
				entries[0], entries[1] = entries[1], entries[0]
			case "count":
				raw["casesCompleted"] = tc.prefix
			case "comparison":
				entries[tc.prefix-1].(map[string]any)["matched"] = true
			case "difference":
				entries[tc.prefix-1].(map[string]any)["differences"] = []string{"ok"}
			}
			raw["entries"], raw["stepsExecuted"] = entries, len(entries)
			receipt.ScenarioReport = json.RawMessage(toJSON(raw))
			if err := os.WriteFile(path, []byte(toJSON(receipt)), 0600); err != nil {
				t.Fatal(err)
			}
			html, err := tutorial([]string{path, "-"}, appearance{Theme: "slate", Mode: "auto"})
			if tc.change != "" && tc.change != "reasonless" {
				if err == nil || len(html) != 0 {
					t.Fatalf("invalid receipt rendered (error=%v)", err)
				}
				return
			}
			if err != nil {
				t.Fatal(err)
			}
			for i, name := range []string{"blank actor", "named actor", "unknown command"} {
				status := "not-run"
				if i+1 < tc.prefix {
					status = "matching"
				} else if i+1 == tc.prefix {
					status = "divergent"
				}
				want := "Lifecycle revision 1 / " + name + " · " + status + "</h3>"
				if !strings.Contains(string(html), want) {
					t.Fatalf("missing %q in review", want)
				}
			}
		})
	}
}
