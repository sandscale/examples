package main

import (
	"bytes"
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
	region := sandscale.WithRegion(box.Region)
	if err := client.Sandboxes.WriteFile(ctx, box.ID, "/workspace/in.txt", []byte("banana\napple\ncherry\n"), region); err != nil {
		return err
	}
	res, err := client.Sandboxes.Exec(ctx, box.ID, sandscale.ExecParams{Shell: "sort in.txt > out.txt"}, region)
	if err != nil {
		return err
	}
	if res.ExitCode != 0 {
		return fmt.Errorf("sort failed: %s", res.Stderr)
	}
	out, err := client.Sandboxes.ReadFile(ctx, box.ID, "/workspace/out.txt", region)
	if err != nil {
		return err
	}
	fmt.Printf("downloaded out.txt: %s\n", strings.ReplaceAll(strings.TrimSpace(string(out)), "\n", ", "))
	if !bytes.Equal(out, []byte("apple\nbanana\ncherry\n")) {
		return fmt.Errorf("unexpected file contents")
	}
	return nil
}
