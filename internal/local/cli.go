// Package local implements the commands run on a team member's machine.
package local

import (
	"errors"
	"fmt"
	"io"
)

const version = "dev"

// Run executes a toa command with the arguments after the program name.
func Run(args []string, stdout io.Writer) error {
	if len(args) != 1 || args[0] != "version" {
		return errors.New("usage: toa version")
	}
	if _, err := fmt.Fprintln(stdout, "toa", version); err != nil {
		return fmt.Errorf("write version: %w", err)
	}
	return nil
}
