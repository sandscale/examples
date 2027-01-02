# GitHub Actions on Sandscale runners

Complete workflow files. Copy one into `.github/workflows/` of a repository that is registered for
the Sandscale runner, and push it. The console fills in your size for you:
[Build hosts, GitHub Actions](https://cloud.sandscale.dev/build-hosts/github-actions).

Status: these files have not yet run on a connected repository. Do not merge this folder until they have.

| File | What it does |
|---|---|
| `sandscale-node.yml` | `npm test` with Node.js 22 |
| `sandscale-python.yml` | pytest with Python 3.13 |
| `sandscale-go.yml` | `go test` with the Go of `go.mod` |
| `sandscale-java.yml` | `./mvnw verify` with Java 21 |
| `sandscale-build.yml` | a small check, then the build on a bigger sandbox |
| `sandscale-parallel.yml` | tests split over 4 sandboxes |
| `sandscale-browser.yml` | Playwright in Chromium, screenshots as an artifact |
| `sandscale-agent-check.yml` and `sandscale-agent-report.yml` | build and test each pull request, then one comment with the result |

Jobs have no Docker and no cache of their own. They reach GitHub and what your organization allows for sandboxes; open web is not needed. Each file says at the top what it does not do.

The files use `sandscale-box-2x4` (2 vCPU, 4 GiB). Change the label for another size.

These files are not part of the nightly run of this repository.
