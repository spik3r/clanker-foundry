package diagram

import (
	"encoding/json"
	"errors"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/spik3r/clanker-foundry/modeling/diagram/contract"
)

// exampleFiles maps each example to the files it generates, manifest included.
var exampleFiles = map[string][]string{
	"order":               {"diagram.svg", "diagram.bpmn", "model.json", "foundry-manifest.json"},
	"flowchart-basic":     {"diagram.svg", "model.json", "foundry-manifest.json"},
	"flowchart-swimlane":  {"diagram.svg", "model.json", "foundry-manifest.json"},
	"flowchart-workflow":  {"diagram.svg", "model.json", "foundry-manifest.json"},
	"flowchart-code":      {"diagram.svg", "model.json", "foundry-manifest.json"},
	"parallel":            {"diagram.svg", "diagram.bpmn", "model.json", "foundry-manifest.json"},
	"rework":              {"diagram.svg", "diagram.bpmn", "model.json", "foundry-manifest.json"},
	"ops-dashboard":       {"dashboard.html", "model.json", "foundry-manifest.json"},
	"ops-dashboard-solid": {"Dashboard.jsx", "dashboard.css", "model.json", "foundry-manifest.json"},
	"sales-dashboard":     {"dashboard.html", "model.json", "foundry-manifest.json"},
	"minimal-dashboard":   {"dashboard.html", "model.json", "foundry-manifest.json"},
	"checkout-sequence":   {"diagram.svg", "model.json", "foundry-manifest.json"},
	"retry-sequence":      {"diagram.svg", "model.json", "foundry-manifest.json"},
	"orders-class":        {"diagram.svg", "model.json", "foundry-manifest.json"},
	"plugins-class":       {"diagram.svg", "model.json", "foundry-manifest.json"},
	"evidence-atlas-page": {"ResearchPage.jsx", "slots.json", "model.json", "foundry-manifest.json"},
}

// TestExamplesMatchGenerated regenerates every example and compares bytes with
// the files committed under examples/generated.
func TestExamplesMatchGenerated(t *testing.T) {
	for name, files := range exampleFiles {
		t.Run(name, func(t *testing.T) {
			raw, err := os.ReadFile(filepath.Join("examples", name+".json"))
			if err != nil {
				t.Fatal(err)
			}
			res, err := Build(raw)
			if err != nil {
				t.Fatal(err)
			}
			drift, err := contract.Drift(res.Files, filepath.Join("examples", "generated", name))
			if err != nil {
				t.Fatal(err)
			}
			if len(drift) > 0 {
				t.Fatalf("committed output differs from regenerated output (run: go run ./cmd/diagramgen generate examples/%s.json <new dir>):\n%s", name, strings.Join(drift, "\n"))
			}
			for _, want := range files {
				if _, ok := res.Files[want]; !ok {
					t.Errorf("output lacks %s", want)
				}
			}
			if len(res.Files) != len(files) {
				t.Errorf("%d output files, want %d", len(res.Files), len(files))
			}
		})
	}
}

func TestManifestAndIdentity(t *testing.T) {
	raw, err := os.ReadFile(filepath.Join("examples", "order.json"))
	if err != nil {
		t.Fatal(err)
	}
	res, err := Build(raw)
	if err != nil {
		t.Fatal(err)
	}
	var id struct{ Contract, Profile, SourceSHA256, CanonicalSHA256 string }
	if err := json.Unmarshal([]byte(res.Identity), &id); err != nil {
		t.Fatal(err)
	}
	if id.Contract != "foundry-generator/v1" || id.Profile != "process-diagram/v1" || id.SourceSHA256 != contract.HexSum(raw) {
		t.Errorf("identity %+v", id)
	}
	var m struct {
		Profile   string
		Generator struct{ ID, Version, Toolchain string }
		Model     struct{ CanonicalSHA256 string }
		Files     []struct {
			Path   string
			SHA256 string
			Bytes  int
		}
	}
	if err := json.Unmarshal(res.Files[contract.ManifestName], &m); err != nil {
		t.Fatal(err)
	}
	if m.Generator.ID != "diagramgen" || m.Generator.Version != "1.4.0" || m.Generator.Toolchain != "go1.27.4" || m.Profile != id.Profile {
		t.Errorf("manifest %+v", m)
	}
	if m.Model.CanonicalSHA256 != id.CanonicalSHA256 {
		t.Errorf("manifest and identity digests differ")
	}
	want := []string{"diagram.bpmn", "diagram.svg", "model.json"}
	if len(m.Files) != len(want) {
		t.Fatalf("manifest lists %d files", len(m.Files))
	}
	for i, f := range m.Files {
		if f.Path != want[i] || f.SHA256 != contract.HexSum(res.Files[f.Path]) || f.Bytes != len(res.Files[f.Path]) {
			t.Errorf("manifest entry %+v", f)
		}
	}
	if !strings.HasSuffix(string(res.Files["model.json"]), "}\n") || !strings.Contains(string(res.Files["model.json"]), "\n  \"id\"") {
		t.Errorf("model.json is not indented with a trailing newline")
	}
}

func TestSourceFormattingDoesNotChangeOutput(t *testing.T) {
	raw, err := os.ReadFile(filepath.Join("examples", "order.json"))
	if err != nil {
		t.Fatal(err)
	}
	var v any
	if err := json.Unmarshal(raw, &v); err != nil {
		t.Fatal(err)
	}
	compact, _ := json.Marshal(v) // also reorders object members
	a, err := Build(raw)
	if err != nil {
		t.Fatal(err)
	}
	b, err := Build(compact)
	if err != nil {
		t.Fatal(err)
	}
	for name, data := range a.Files {
		if string(data) != string(b.Files[name]) {
			t.Errorf("%s differs for a reformatted source", name)
		}
	}
	if a.Identity == b.Identity {
		t.Errorf("identity lines should differ in sourceSHA256")
	}
}

func TestSelect(t *testing.T) {
	want := []string{"architecture-diagram/v1", "class-diagram/v1", "dashboard/v1", "flowchart/v1", "process-diagram/v1", "research-page/v1", "security-report/v1", "sequence-diagram/v1"}
	if got := Supported(); strings.Join(got, ",") != strings.Join(want, ",") {
		t.Errorf("supported profiles %v", got)
	}
	for _, raw := range []string{
		``, `[]`, `{}`, `{"profileVersion":"class-diagram/v2"}`, `{"profileVersion":7}`, `not json`,
		`{"profileVersion":"process-diagram/v1"}`, // selected, then refused by the profile
		`{"profileVersion":"dashboard/v1"}`,
		`{"profileVersion":"sequence-diagram/v1"}`,
		`{"profileVersion":"class-diagram/v1"}`,
	} {
		_, err := Build([]byte(raw))
		var me contract.ModelError
		if err == nil {
			t.Errorf("Build(%q) accepted", raw)
		} else if !errors.As(err, &me) {
			t.Errorf("Build(%q) error %v is not a model error", raw, err)
		}
	}
}

func TestDashboardIdentityAndManifest(t *testing.T) {
	raw, err := os.ReadFile(filepath.Join("examples", "ops-dashboard.json"))
	if err != nil {
		t.Fatal(err)
	}
	res, err := Build(raw)
	if err != nil {
		t.Fatal(err)
	}
	var id struct{ Contract, Profile, SourceSHA256, CanonicalSHA256 string }
	if err := json.Unmarshal([]byte(res.Identity), &id); err != nil {
		t.Fatal(err)
	}
	if id.Profile != "dashboard/v1" || id.SourceSHA256 != contract.HexSum(raw) {
		t.Errorf("identity %+v", id)
	}
	var m struct {
		Profile   string
		Generator struct{ ID, Version, Toolchain string }
		Model     struct{ CanonicalSHA256 string }
		Files     []struct {
			Path   string
			SHA256 string
			Bytes  int
		}
	}
	if err := json.Unmarshal(res.Files[contract.ManifestName], &m); err != nil {
		t.Fatal(err)
	}
	if m.Profile != "dashboard/v1" || m.Generator.Version != "1.4.0" || m.Model.CanonicalSHA256 != id.CanonicalSHA256 {
		t.Errorf("manifest %+v", m)
	}
	if len(m.Files) != 2 || m.Files[0].Path != "dashboard.html" || m.Files[1].Path != "model.json" {
		t.Fatalf("manifest files %+v", m.Files)
	}
	for _, f := range m.Files {
		if f.SHA256 != contract.HexSum(res.Files[f.Path]) || f.Bytes != len(res.Files[f.Path]) {
			t.Errorf("manifest entry %+v", f)
		}
	}
}

func TestSecurityReportWordManifest(t *testing.T) {
	raw, err := os.ReadFile(filepath.Join("examples", "security-reports", "progress.json"))
	if err != nil {
		t.Fatal(err)
	}
	res, err := Build(raw)
	if err != nil {
		t.Fatal(err)
	}
	var m struct {
		Profile   string
		Generator struct{ Version string }
		Files     []struct {
			Path   string
			SHA256 string
		}
	}
	if err := json.Unmarshal(res.Files[contract.ManifestName], &m); err != nil {
		t.Fatal(err)
	}
	if m.Profile != "security-report/v1" || m.Generator.Version != "1.5.0" {
		t.Fatalf("wrong manifest identity: %+v", m)
	}
	for _, f := range m.Files {
		if f.Path == "report.docx" && f.SHA256 == contract.HexSum(res.Files[f.Path]) {
			return
		}
	}
	t.Fatal("manifest lacks the Word file hash")
}

func TestDashboardNumberSpellingDoesNotChangeOutput(t *testing.T) {
	raw, err := os.ReadFile(filepath.Join("examples", "ops-dashboard.json"))
	if err != nil {
		t.Fatal(err)
	}
	respelled := strings.Replace(string(raw), `["Tue", 135, 130]`, `["Tue", 135.0, 130.00]`, 1)
	if respelled == string(raw) {
		t.Fatal("fixture text missing")
	}
	a, err := Build(raw)
	if err != nil {
		t.Fatal(err)
	}
	b, err := Build([]byte(respelled))
	if err != nil {
		t.Fatal(err)
	}
	for name, data := range a.Files {
		if string(data) != string(b.Files[name]) {
			t.Errorf("%s differs for a respelled number", name)
		}
	}
}

// TestUMLIdentityAndManifest checks the identity line and manifest of one
// model of each UML-style profile.
func TestUMLIdentityAndManifest(t *testing.T) {
	for name, profile := range map[string]string{"checkout-sequence": "sequence-diagram/v1", "orders-class": "class-diagram/v1"} {
		raw, err := os.ReadFile(filepath.Join("examples", name+".json"))
		if err != nil {
			t.Fatal(err)
		}
		res, err := Build(raw)
		if err != nil {
			t.Fatal(err)
		}
		var id struct{ Contract, Profile, SourceSHA256, CanonicalSHA256 string }
		if err := json.Unmarshal([]byte(res.Identity), &id); err != nil {
			t.Fatal(err)
		}
		if id.Contract != "foundry-generator/v1" || id.Profile != profile || id.SourceSHA256 != contract.HexSum(raw) {
			t.Errorf("%s: identity %+v", name, id)
		}
		var m struct {
			Profile   string
			Generator struct{ ID, Version, Toolchain string }
			Model     struct{ CanonicalSHA256 string }
			Files     []struct {
				Path   string
				SHA256 string
				Bytes  int
			}
		}
		if err := json.Unmarshal(res.Files[contract.ManifestName], &m); err != nil {
			t.Fatal(err)
		}
		if m.Profile != profile || m.Generator.ID != "diagramgen" || m.Generator.Version != "1.4.0" || m.Generator.Toolchain != "go1.27.4" || m.Model.CanonicalSHA256 != id.CanonicalSHA256 {
			t.Errorf("%s: manifest %+v", name, m)
		}
		if len(m.Files) != 2 || m.Files[0].Path != "diagram.svg" || m.Files[1].Path != "model.json" {
			t.Fatalf("%s: manifest files %+v", name, m.Files)
		}
		for _, f := range m.Files {
			if f.SHA256 != contract.HexSum(res.Files[f.Path]) || f.Bytes != len(res.Files[f.Path]) {
				t.Errorf("%s: manifest entry %+v", name, f)
			}
		}
	}
}

// TestResearchPageIdentityAndManifest checks the identity line and manifest of
// the research-page example.
func TestResearchPageIdentityAndManifest(t *testing.T) {
	raw, err := os.ReadFile(filepath.Join("examples", "evidence-atlas-page.json"))
	if err != nil {
		t.Fatal(err)
	}
	res, err := Build(raw)
	if err != nil {
		t.Fatal(err)
	}
	var id struct{ Contract, Profile, SourceSHA256, CanonicalSHA256 string }
	if err := json.Unmarshal([]byte(res.Identity), &id); err != nil {
		t.Fatal(err)
	}
	if id.Contract != "foundry-generator/v1" || id.Profile != "research-page/v1" || id.SourceSHA256 != contract.HexSum(raw) {
		t.Errorf("identity %+v", id)
	}
	var m struct {
		Profile   string
		Generator struct{ ID, Version, Toolchain string }
		Model     struct{ CanonicalSHA256 string }
		Files     []struct {
			Path   string
			SHA256 string
			Bytes  int
		}
	}
	if err := json.Unmarshal(res.Files[contract.ManifestName], &m); err != nil {
		t.Fatal(err)
	}
	if m.Profile != "research-page/v1" || m.Generator.ID != "diagramgen" || m.Generator.Version != "1.4.0" || m.Generator.Toolchain != "go1.27.4" || m.Model.CanonicalSHA256 != id.CanonicalSHA256 {
		t.Errorf("manifest %+v", m)
	}
	var paths []string
	for _, f := range m.Files {
		paths = append(paths, f.Path)
		if f.SHA256 != contract.HexSum(res.Files[f.Path]) || f.Bytes != len(res.Files[f.Path]) {
			t.Errorf("manifest entry %+v", f)
		}
	}
	if got := strings.Join(paths, ","); got != "ResearchPage.jsx,model.json,slots.json" {
		t.Errorf("manifest files %s", got)
	}
}

// TestUMLSourceFormattingDoesNotChangeOutput reformats and reorders the
// members of one model of each profile and expects identical output.
func TestUMLSourceFormattingDoesNotChangeOutput(t *testing.T) {
	for _, name := range []string{"checkout-sequence", "retry-sequence", "orders-class", "plugins-class", "evidence-atlas-page"} {
		raw, err := os.ReadFile(filepath.Join("examples", name+".json"))
		if err != nil {
			t.Fatal(err)
		}
		var v any
		if err := json.Unmarshal(raw, &v); err != nil {
			t.Fatal(err)
		}
		compact, _ := json.Marshal(v) // also reorders object members
		a, err := Build(raw)
		if err != nil {
			t.Fatal(err)
		}
		b, err := Build(compact)
		if err != nil {
			t.Fatal(err)
		}
		for f, data := range a.Files {
			if string(data) != string(b.Files[f]) {
				t.Errorf("%s: %s differs for a reformatted source", name, f)
			}
		}
	}
}
