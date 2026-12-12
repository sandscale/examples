package main

import (
	"context"
	"fmt"
	"log"
	"os"
	"strings"

	sandscale "github.com/sandscale/sandscale-go"
)

func main() {
	ctx := context.Background()
	client, err := sandscale.NewClient(sandscale.WithAPIKey(os.Getenv("SANDSCALE_API_KEY")))
	if err != nil {
		log.Fatal(err)
	}
	box, err := client.Sandboxes.Create(ctx, sandscale.CreateSandboxParams{Template: "builtin:python", TTLSeconds: 300})
	if err != nil {
		log.Fatal(err)
	}
	fmt.Printf("sandbox %s is %s\n", box.ID, box.Status)

	runErr := run(ctx, client, box)
	if err := client.Sandboxes.Stop(ctx, box.ID, sandscale.WithRegion(box.Region)); err != nil {
		log.Print(err)
	}
	fmt.Println("stopped")
	if runErr != nil {
		log.Fatal(runErr)
	}
}

func run(ctx context.Context, client *sandscale.Client, box *sandscale.Sandbox) error {
	res, err := client.Sandboxes.Exec(ctx, box.ID, sandscale.ExecParams{Shell: `python3 -c "print(6 * 7)"`}, sandscale.WithRegion(box.Region))
	if err != nil {
		return err
	}
	fmt.Printf("stdout: %s\n", strings.TrimSpace(res.Stdout))
	fmt.Printf("exit code: %d\n", res.ExitCode)
	if res.ExitCode != 0 || strings.TrimSpace(res.Stdout) != "42" {
		return fmt.Errorf("unexpected result")
	}
	return nil
}
