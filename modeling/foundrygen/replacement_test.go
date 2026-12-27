package foundrygen

import (
	"encoding/json"
	"os"
	"path/filepath"
	"strconv"
	"strings"
	"testing"
)

func TestReplacementPreservesConsumerFilesAndOtherOutputs(t *testing.T) {
	project := scratch(t)
	if code, _, stderr := runCLI(t, "generate", project); code != 0 {
		t.Fatalf("generate: %d %s", code, stderr)
	}
	browser := filepath.Join(project, "internal/browser")
	sample := filepath.Join(project, "internal/sample")
	// The first output is independently eligible for repair. The later
	// refusal must prevent that repair as well as preserving the suite.
	flipByte(t, firstGenerated(t, browser))
	suite := filepath.Join(sample, "acceptance.mjs")
	writeFile(t, suite, "export const expected = [true, false];\n")
	before := snapshot(t, project)

	if code, stdout, stderr := runCLI(t, "check", project); code != 3 || stdout != "" || !strings.Contains(stderr, "drift: unexpected acceptance.mjs") {
		t.Fatalf("check: code %d stdout %q stderr %q", code, stdout, stderr)
	}
	for _, verb := range []string{"plan", "generate"} {
		code, stdout, stderr := runCLI(t, verb, project)
		if code != 2 || stdout != "" || !strings.Contains(stderr, "acceptance.mjs") {
			t.Errorf("%s: code %d stdout %q stderr %q", verb, code, stdout, stderr)
		}
		if !sameSnapshot(before, snapshot(t, project)) {
			t.Errorf("%s changed the project after encountering an undeclared file", verb)
		}
	}
}

func TestReplacementRefusesGeneratorOrProfileChanges(t *testing.T) {
	for _, scenario := range []string{"copied foreign manifest", "swapped destinations", "same generator wrong profile"} {
		t.Run(scenario, func(t *testing.T) {
			project := scratch(t)
			if code, _, stderr := runCLI(t, "generate", project); code != 0 {
				t.Fatalf("generate: %d %s", code, stderr)
			}
			browser := filepath.Join(project, "internal/browser")
			sample := filepath.Join(project, "internal/sample")
			flipByte(t, firstGenerated(t, browser))
			wantPaths := []string{"internal/sample:"}
			switch scenario {
			case "copied foreign manifest":
				manifest := readFile(t, filepath.Join(browser, outputManifest))
				if !strings.Contains(manifest, "\"path\": \"go.mod\"") {
					t.Fatal("genuine tuic manifest does not declare go.mod")
				}
				if err := os.RemoveAll(sample); err != nil {
					t.Fatal(err)
				}
				writeFile(t, filepath.Join(sample, outputManifest), manifest)
				writeFile(t, filepath.Join(sample, "go.mod"), "module invented.consumer\n\ngo 1.27.4\n")
			case "swapped destinations":
				writeFile(t, filepath.Join(project, "foundry.json"), projectJSON(
					out("tuic", "design/browser.json", "internal/sample")+","+
						out("jsonvalidator", "design/sample.json", "internal/browser")))
				wantPaths = append(wantPaths, "internal/browser:")
			case "same generator wrong profile":
				manifestPath := filepath.Join(sample, outputManifest)
				original := readFile(t, manifestPath)
				wrongProfile := strings.Replace(original, "\"profile\": \"json-boolean/v1\"", "\"profile\": \"record-browser/v1\"", 1)
				if wrongProfile == original {
					t.Fatal("genuine jsonvalidator manifest does not name the expected profile")
				}
				writeFile(t, manifestPath, wrongProfile)
			}
			before := snapshot(t, project)
			code, stdout, stderr := runCLI(t, "check", project)
			if code != 3 || stdout != "" || (scenario == "copied foreign manifest" && !strings.Contains(stderr, "drift: unexpected go.mod")) {
				t.Fatalf("check: code %d stdout %q stderr %q", code, stdout, stderr)
			}
			for _, verb := range []string{"plan", "generate"} {
				code, stdout, stderr := runCLI(t, verb, project)
				if code != 2 || stdout != "" || !strings.Contains(stderr, "generator/profile") {
					t.Errorf("%s: code %d stdout %q stderr %q", verb, code, stdout, stderr)
				}
				for _, path := range wantPaths {
					if !strings.Contains(stderr, path) {
						t.Errorf("%s did not name the refused output %s: %s", verb, path, stderr)
					}
				}
				if !sameSnapshot(before, snapshot(t, project)) {
					t.Errorf("%s changed the project despite a generator/profile mismatch", verb)
				}
			}
		})
	}
}

func TestReplacementRepairsDeclaredMissingAndEditedFiles(t *testing.T) {
	project := scratch(t)
	if code, _, stderr := runCLI(t, "generate", project); code != 0 {
		t.Fatalf("generate: %d %s", code, stderr)
	}
	sample := filepath.Join(project, "internal/sample")
	frozen := snapshot(t, sample)
	missing := filepath.Join(sample, "validator.go")
	if err := os.Remove(missing); err != nil {
		t.Fatal(err)
	}
	flipByte(t, filepath.Join(sample, "validator.ts"))
	manifestPath := filepath.Join(sample, outputManifest)
	raw := readFile(t, manifestPath)
	var previous priorOutputManifest
	if err := json.Unmarshal([]byte(raw), &previous); err != nil {
		t.Fatal(err)
	}
	older := strings.Replace(raw, strconv.Quote(previous.Generator.Version), strconv.Quote("0.0.0"), 1)
	if older == raw {
		t.Fatal("fixture did not change the generator version")
	}
	writeFile(t, manifestPath, older)
	planActions(t, project, "unchanged", "replace")

	if code, _, stderr := runCLI(t, "generate", project); code != 0 {
		t.Fatalf("repair: %d %s", code, stderr)
	}
	after := snapshot(t, sample)
	if len(after) != len(frozen) {
		t.Fatalf("repaired inventory has %d files, want %d", len(after), len(frozen))
	}
	for name, entry := range frozen {
		if repaired, ok := after[name]; !ok || repaired.data != entry.data {
			t.Errorf("regeneration did not reproduce %s", name)
		}
	}
	if code, _, stderr := runCLI(t, "check", project); code != 0 {
		t.Fatalf("check after repair: %d %s", code, stderr)
	}
}

func TestReplacementInventoryRejectsUnexpectedOrUnsafeEntries(t *testing.T) {
	original := readFile(t, filepath.Join(repoRoot(t), "modeling/jsonvalidator/testdata/sample/foundry-manifest.json"))
	nested := strings.Replace(original, "\"path\": \"validator.go\"", "\"path\": \"nested/validator.go\"", 1)
	if nested == original {
		t.Fatal("fixture manifest lacks validator.go")
	}

	for _, tc := range []struct {
		name    string
		want    string
		prepare func(t *testing.T, root string)
	}{
		{"declared ancestors and missing declared file", "", func(t *testing.T, root string) {
			writeFile(t, filepath.Join(root, "nested/validator.go"), "edited bytes\n")
		}},
		{"nested extra file", "nested/acceptance.mjs", func(t *testing.T, root string) {
			writeFile(t, filepath.Join(root, "nested/acceptance.mjs"), "independent cases\n")
		}},
		{"nested extra empty directory", "nested/notes", func(t *testing.T, root string) {
			if err := os.MkdirAll(filepath.Join(root, "nested/notes"), 0o755); err != nil {
				t.Fatal(err)
			}
		}},
		{"incomplete inventory", "validator.go", func(t *testing.T, root string) {
			writeFile(t, filepath.Join(root, "validator.go"), "unlisted in this inventory\n")
		}},
		{"malformed manifest", "invalid prior", func(t *testing.T, root string) {
			writeFile(t, filepath.Join(root, outputManifest), "{")
		}},
		{"duplicate manifest key", "incorrect manifest encoding", func(t *testing.T, root string) {
			duplicate := strings.Replace(nested, "{\n", "{\n  \"profile\": \"duplicate\",\n", 1)
			writeFile(t, filepath.Join(root, outputManifest), duplicate)
		}},
		{"unsafe manifest path", "unsafe inventory path", func(t *testing.T, root string) {
			unsafe := strings.Replace(nested, "nested/validator.go", "../validator.go", 1)
			writeFile(t, filepath.Join(root, outputManifest), unsafe)
		}},
		{"file used as an ancestor", "is below a file", func(t *testing.T, root string) {
			conflict := strings.Replace(nested, "nested/validator.go", "nested", 1)
			conflict = strings.Replace(conflict, "validator.ts", "nested/validator.ts", 1)
			writeFile(t, filepath.Join(root, outputManifest), conflict)
		}},
		{"declared ancestor is a file", "nested", func(t *testing.T, root string) {
			writeFile(t, filepath.Join(root, "nested"), "not a directory")
		}},
		{"declared file is a directory", "validator.ts", func(t *testing.T, root string) {
			if err := os.Mkdir(filepath.Join(root, "validator.ts"), 0o755); err != nil {
				t.Fatal(err)
			}
		}},
		{"declared file is a symlink", "validator.ts", func(t *testing.T, root string) {
			target := filepath.Join(t.TempDir(), "target")
			writeFile(t, target, "external bytes")
			if err := os.Symlink(target, filepath.Join(root, "validator.ts")); err != nil {
				t.Fatal(err)
			}
		}},
		{"manifest is a symlink", "cannot read prior", func(t *testing.T, root string) {
			target := filepath.Join(t.TempDir(), outputManifest)
			writeFile(t, target, nested)
			manifest := filepath.Join(root, outputManifest)
			if err := os.Remove(manifest); err != nil {
				t.Fatal(err)
			}
			if err := os.Symlink(target, manifest); err != nil {
				t.Fatal(err)
			}
		}},
	} {
		t.Run(tc.name, func(t *testing.T) {
			root := t.TempDir()
			writeFile(t, filepath.Join(root, outputManifest), nested)
			tc.prepare(t, root)
			err := replacementInventory(root, "jsonvalidator", "json-boolean/v1")
			if tc.want == "" {
				if err != nil {
					t.Fatal(err)
				}
			} else if err == nil || codeOf(err) != exitRefused || !strings.Contains(err.Error(), tc.want) {
				t.Fatalf("want refusal naming %q, got %v", tc.want, err)
			}
		})
	}
}
