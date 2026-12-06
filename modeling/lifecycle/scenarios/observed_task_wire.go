package scenarios

import "github.com/spik3r/clanker-foundry/modeling/lifecycle/strictjson"

// ValidateObservedTaskWire accepts a native report's nullable observed task field.
// It checks wire shape only, not the result's behavior or provenance.
func ValidateObservedTaskWire(raw []byte) error {
	var task *taskDTO
	if err := strictjson.Decode(raw, &task, MaxReportBytes, MaxDepth); err != nil {
		return err
	}
	if task != nil {
		_, err := fromTask(*task)
		return err
	}
	return nil
}
