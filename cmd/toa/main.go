// Command toa runs the local ToA CLI.
package main

import (
	"fmt"
	"os"

	"github.com/Table-of-Agents/toa/internal/local"
)

func main() {
	if err := local.Run(os.Args[1:], os.Stdout); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
