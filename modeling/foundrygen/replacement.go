package foundrygen

import (
	"bytes"
	"encoding/json"
	"io/fs"
	"os"
	"path"
	"path/filepath"
	"regexp"
	"strings"
)

const (
	outputManifest   = "foundry-manifest.json"
	maxManifestBytes = 1 << 20
)

var manifestVersionRE = regexp.MustCompile("^[0-9]+\\.[0-9]+\\.[0-9]+$")

type outputManifestFile struct {
	Path   string `json:"path"`
	SHA256 string `json:"sha256"`
	Bytes  int64  `json:"bytes"`
}

type priorOutputManifest struct {
	ManifestVersion string `json:"manifestVersion"`
	Profile         string `json:"profile"`
	Generator       struct {
		ID        string `json:"id"`
		Version   string `json:"version"`
		Toolchain string `json:"toolchain"`
	} `json:"generator"`
	Model struct {
		CanonicalSHA256 string `json:"canonicalSHA256"`
	} `json:"model"`
	Files []outputManifestFile `json:"files"`
}

// replacementInventory checks the complete existing tree against the prior
// manifest for the selected generator and profile. Declared files can be
// edited or absent because replacement repairs that drift.
func replacementInventory(root, generator, profile string) error {
	info, err := os.Lstat(root)
	if err != nil {
		return refuse("cannot inspect the existing output: %v", err)
	}
	if !info.IsDir() {
		return refuse("existing output is not a real directory; refusing replacement")
	}
	data, err := readLimited(filepath.Join(root, outputManifest), maxManifestBytes)
	if err != nil {
		return refuse("cannot read prior %s: %v", outputManifest, err)
	}
	allowed, err := replacementPaths(data, generator, profile)
	if err != nil {
		return err
	}
	return filepath.WalkDir(root, func(name string, entry fs.DirEntry, err error) error {
		if err != nil {
			return refuse("cannot inventory the existing output: %v", err)
		}
		if name == root {
			if !entry.IsDir() {
				return refuse("existing output is not a real directory; refusing replacement")
			}
			return nil
		}
		rel, err := filepath.Rel(root, name)
		if err != nil {
			return refuse("cannot inventory the existing output: %v", err)
		}
		rel = filepath.ToSlash(rel)
		directory, ok := allowed[rel]
		if !ok {
			return refuse("unexpected undeclared output entry %q; refusing replacement", rel)
		}
		if entry.IsDir() != directory || (!directory && !entry.Type().IsRegular()) {
			return refuse("output entry %q is not the declared regular file or directory; refusing replacement", rel)
		}
		return nil
	})
}

// replacementPaths maps each allowed entry to whether it must be a directory.
func replacementPaths(data []byte, generator, profile string) (map[string]bool, error) {
	var manifest priorOutputManifest
	invalid := "invalid prior " + outputManifest
	if err := json.Unmarshal(data, &manifest); err != nil {
		return nil, refuse("%s: expected a manifest object", invalid)
	}
	// A canonical round trip enforces the existing manifest wire format,
	// including exact field names, required fields, and no duplicate keys.
	var canonical bytes.Buffer
	enc := json.NewEncoder(&canonical)
	enc.SetEscapeHTML(false)
	enc.SetIndent("", "  ")
	if err := enc.Encode(manifest); err != nil || !bytes.Equal(canonical.Bytes(), data) {
		return nil, refuse("%s: incorrect manifest encoding", invalid)
	}
	if manifest.ManifestVersion != "foundry-generator-manifest/v1" ||
		strings.TrimSpace(manifest.Profile) == "" || !idRE.MatchString(manifest.Generator.ID) ||
		!manifestVersionRE.MatchString(manifest.Generator.Version) || strings.TrimSpace(manifest.Generator.Toolchain) == "" ||
		!hex64RE.MatchString(manifest.Model.CanonicalSHA256) || len(manifest.Files) == 0 {
		return nil, refuse("%s: invalid manifest fields or empty inventory", invalid)
	}

	if manifest.Generator.ID != generator || manifest.Profile != profile {
		return nil, refuse("prior manifest generator/profile %q / %q does not match selected %q / %q. Use a new output path or move the old output aside",
			manifest.Generator.ID, manifest.Profile, generator, profile)
	}

	allowed := map[string]bool{outputManifest: false}
	for i, file := range manifest.Files {
		if ValidRelPath(file.Path) != nil || !filepath.IsLocal(filepath.FromSlash(file.Path)) {
			return nil, refuse("%s: unsafe inventory path %q", invalid, file.Path)
		}
		if (i > 0 && file.Path <= manifest.Files[i-1].Path) || !hex64RE.MatchString(file.SHA256) || file.Bytes < 0 {
			return nil, refuse("%s: invalid inventory entry %q", invalid, file.Path)
		}
		if _, exists := allowed[file.Path]; exists {
			return nil, refuse("%s: conflicting inventory path %q", invalid, file.Path)
		}
		for parent := path.Dir(file.Path); parent != "."; parent = path.Dir(parent) {
			if directory, exists := allowed[parent]; exists && !directory {
				return nil, refuse("%s: inventory path %q is below a file", invalid, file.Path)
			}
			allowed[parent] = true
		}
		allowed[file.Path] = false
	}
	return allowed, nil
}
