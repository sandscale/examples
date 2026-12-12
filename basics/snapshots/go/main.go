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
	if err := run(ctx, client); err != nil {
		log.Fatal(err)
	}
}

func run(ctx context.Context, client *sandscale.Client) error {
	base, err := client.Sandboxes.Create(ctx, sandscale.CreateSandboxParams{Template: "builtin:base", TTLSeconds: 300})
	if err != nil {
		return err
	}
	if err := client.Sandboxes.WriteFile(ctx, base.ID, "/workspace/state.txt", []byte("prepared\n"), sandscale.WithRegion(base.Region)); err != nil {
		client.Sandboxes.Stop(ctx, base.ID, sandscale.WithRegion(base.Region))
		return err
	}
	snap, err := client.Sandboxes.Snapshot(ctx, base.ID, sandscale.SnapshotParams{Label: "prepared-workspace"}, sandscale.WithRegion(base.Region))
	client.Sandboxes.Stop(ctx, base.ID, sandscale.WithRegion(base.Region))
	if err != nil {
		return err
	}
	fmt.Printf("snapshot %s is %s\n", snap.ID, snap.Status)

	restored, err := client.Sandboxes.Create(ctx, sandscale.CreateSandboxParams{SnapshotID: snap.ID, TTLSeconds: 300})
	if err != nil {
		return err
	}
	defer client.Sandboxes.Stop(ctx, restored.ID, sandscale.WithRegion(restored.Region))
	res, err := client.Sandboxes.Exec(ctx, restored.ID, sandscale.ExecParams{Shell: "cat /workspace/state.txt"}, sandscale.WithRegion(restored.Region))
	if err != nil {
		return err
	}
	fmt.Printf("restored: %s\n", strings.TrimSpace(res.Stdout))
	if strings.TrimSpace(res.Stdout) != "prepared" {
		return fmt.Errorf("snapshot not restored")
	}
	if err := client.Snapshots.Delete(ctx, snap.ID); err != nil {
		return err
	}
	fmt.Println("snapshot deleted")
	return nil
}
