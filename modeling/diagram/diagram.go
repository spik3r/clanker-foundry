// Package diagram selects a diagram profile by the model's profileVersion and
// builds its output under Foundry generator contract v1. Each profile lives in
// its own package and implements contract.Profile; add a new one to profiles.
package diagram

import (
	"encoding/json"
	"fmt"
	"sort"
	"strings"

	"github.com/spik3r/clanker-foundry/modeling/diagram/architecture"
	"github.com/spik3r/clanker-foundry/modeling/diagram/class"
	"github.com/spik3r/clanker-foundry/modeling/diagram/contract"
	"github.com/spik3r/clanker-foundry/modeling/diagram/dashboard"
	"github.com/spik3r/clanker-foundry/modeling/diagram/flowchart"
	"github.com/spik3r/clanker-foundry/modeling/diagram/process"
	"github.com/spik3r/clanker-foundry/modeling/diagram/researchpage"
	"github.com/spik3r/clanker-foundry/modeling/diagram/securityreport"
	"github.com/spik3r/clanker-foundry/modeling/diagram/sequence"
)

// Generator identity. Toolchain is the Go release this generator was
// qualified with; it is a constant, not detected at run time. Any change that
// alters emitted bytes for an existing model needs a new version for that
// output. Profiles with independent output changes can advance separately.
const (
	GeneratorID      = "diagramgen"
	GeneratorVersion = "1.4.0"
	Toolchain        = "go1.27.4"

	securityReportGeneratorVersion = "1.5.0"
)

// Self is the default generator identity for diagram profiles.
var Self = contract.Generator{ID: GeneratorID, Version: GeneratorVersion, Toolchain: Toolchain}

// profiles lists the supported profiles by profileVersion.
var profiles = map[string]contract.Profile{
	architecture.Profile:   architecture.Profiler{},
	process.Profile:        process.Profiler{},
	flowchart.Profile:      flowchart.Profiler{},
	dashboard.Profile:      dashboard.Profiler{},
	sequence.Profile:       sequence.Profiler{},
	class.Profile:          class.Profiler{},
	researchpage.Profile:   researchpage.Profiler{},
	securityreport.Profile: securityreport.Profiler{},
}

// Supported returns the supported profileVersion values, sorted.
func Supported() []string {
	var names []string
	for name := range profiles {
		names = append(names, name)
	}
	sort.Strings(names)
	return names
}

// Select returns the profile a model asks for. Strict decoding is the
// profile's job; this only reads profileVersion.
func Select(raw []byte) (contract.Profile, error) {
	if len(raw) > contract.MaxModelBytes {
		return nil, contract.Refuse("model is larger than %d bytes", contract.MaxModelBytes)
	}
	var head struct {
		ProfileVersion string `json:"profileVersion"`
	}
	if err := json.Unmarshal(raw, &head); err != nil {
		return nil, contract.Refuse("not a JSON object: %v", err)
	}
	p, ok := profiles[head.ProfileVersion]
	if !ok {
		return nil, contract.Refuse("unsupported profileVersion %q; supported: %s",
			head.ProfileVersion, strings.Join(Supported(), ", "))
	}
	return p, nil
}

// Build selects the profile and computes the complete output for raw. It
// performs no I/O.
func Build(raw []byte) (contract.Result, error) {
	p, err := Select(raw)
	if err != nil {
		return contract.Result{}, err
	}
	g := Self
	if p.ID() == securityreport.Profile {
		g.Version = securityReportGeneratorVersion
	}
	res, err := contract.Assemble(p, g, raw)
	if err != nil {
		return contract.Result{}, fmt.Errorf("%s: %w", p.ID(), err)
	}
	return res, nil
}
