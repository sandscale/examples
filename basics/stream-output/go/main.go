package main

import (
	"context"
	"fmt"
	"log"
	"os"
	"strings"
	"time"

	sandscale "github.com/sandscale/sandscale-go"
)

func main() {
	ctx := context.Background()
	client, err := sandscale.NewClient(sandscale.WithAPIKey(os.Getenv("SANDSCALE_API_KEY")))
	if err != nil {
		log.Fatal(err)
	}
	box, err := client.Sandboxes.Create(ctx, sandscale.CreateSandboxParams{Template: "builtin:base", TTLSeconds: 300})
	if err != nil {
		log.Fatal(err)
	}
	runErr := run(ctx, client, box)
	if err := client.Sandboxes.Stop(ctx, box.ID, sandscale.WithRegion(box.Region)); err != nil {
		log.Print(err)
	}
	if runErr != nil {
		log.Fatal(runErr)
	}
}

func run(ctx context.Context, client *sandscale.Client, box *sandscale.Sandbox) error {
	started := time.Now()
	res, err := client.Sandboxes.Exec(ctx, box.ID, sandscale.ExecParams{
		Shell:   `for i in 1 2 3 4; do echo "step $i"; sleep 3; done; echo "warning: done" >&2`,
		Timeout: 60 * time.Second,
		OnStdout: func(s string) {
			fmt.Printf("[%.1fs] %s", time.Since(started).Seconds(), s)
		},
		OnStderr: func(s string) { fmt.Printf("[stderr] %s", s) },
	}, sandscale.WithRegion(box.Region))
	if err != nil {
		return err
	}
	fmt.Printf("exit code %d\n", res.ExitCode)
	if res.ExitCode != 0 || !strings.Contains(res.Stdout, "step 4") {
		return fmt.Errorf("unexpected output")
	}
	return nil
}
