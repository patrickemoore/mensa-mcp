# Hosting

The public instance runs on Google Cloud Run in Zurich (`europe-west6`), with no sign-in:
the menus are public, and the server only reads them. Everything is in `infra/` (OpenTofu)
and deploys from GitHub Actions. Expected bill and the hard spending limit:
[cost.md](cost.md).

## What gets created

| Resource | Why |
| --- | --- |
| Cloud Run service `mensa-mcp` | Runs the ghcr.io image with `--http`; public (`invoker_iam_disabled`), scale to zero, at most 1 instance, 1 vCPU, 512 MiB, stateless MCP sessions |
| Artifact Registry remote repository `ghcr` | Cloud Run cannot pull from ghcr.io; this proxies and caches the public image |
| Service account `mensa-mcp-run` | Runtime identity; may unlink billing from the project (`roles/billing.projectManager`) |
| Budget, Pub/Sub topic and push subscription, service account `mensa-mcp-budget` | The hard spending limit: see [cost.md](cost.md#hard-spending-limit) |

## Contract

| Kind | Name | Meaning |
| --- | --- | --- |
| Variable | `project_id` | Google Cloud project |
| Variable | `billing_account` | Billing account linked to it (deploys read it from the project) |
| Variable | `region` | Default `europe-west6` |
| Variable | `image` | ghcr.io image path, by digest in deploys; default `patrickemoore/mensa-mcp:main` |
| Variable | `budget_amount` | Monthly hard limit, default 5 |
| Output | `service_url`, `mcp_url` | Public URL and MCP endpoint |
| Container env | `PORT` | Set by Cloud Run |
| Container env | `FASTMCP_STATELESS_HTTP` | `true`: no MCP session state to lose on scale to zero |
| Container env | `MENSA_MCP_BASE_URL`, `MENSA_MCP_BUDGET_SERVICE_ACCOUNT`, `GOOGLE_CLOUD_PROJECT` | Enable and configure `/budget` |
| Workflows | project `mensa-mcp-zurich`, number `995004435250` | Written into `ci.yml`, `ops.yml` and `live.yml` (neither is secret: the number is part of the public URL) |

## One-time setup

1. In [Cloud Shell](https://shell.cloud.google.com), as the billing account's admin:
   ```sh
   curl -fsSLO https://raw.githubusercontent.com/patrickemoore/mensa-mcp/main/scripts/gcp-bootstrap.sh
   bash gcp-bootstrap.sh PROJECT_ID
   ```
   It creates the project if needed, links billing, creates the versioned state bucket
   `PROJECT_ID-tofu-state`, and lets this repository's GitHub Actions deploy through
   Workload Identity Federation: only CI on pushes to `main` and manual runs of the Ops
   workflow, no keys. In a Google Workspace organization it also allows the Cloud Billing
   publisher grant that domain restricted sharing would otherwise refuse.
2. Put the project ID and number the script prints into `ci.yml`, `ops.yml` and `live.yml`.
   The public instance uses `mensa-mcp-zurich` (number `995004435250`).

## Deploys

Every push to `main` that passes all checks publishes the image to ghcr.io, then the
**Deploy to Cloud Run** job applies `infra/` with that image's digest and checks the live
endpoint (`scripts/remote_smoke.py`: the five tools, and `/budget` refusing strangers).

For anything else, run the **Ops** workflow with a shell command; it has gcloud and tofu
signed in. For example `bash scripts/deploy.sh "$PROJECT"` redeploys, and
`gcloud run services logs read mensa-mcp --region europe-west6 --project "$PROJECT"` shows
logs. Logs of a public repository are public, so the workflow masks Google access tokens.

Locally, with your own `gcloud auth application-default login`:
`bash scripts/deploy.sh PROJECT_ID`.

## Provider lock file

The sandbox this was written in cannot reach `registry.opentofu.org`, so
`infra/.terraform.lock.hcl` is committed and CI runs `tofu init -lockfile=readonly`. When
`infra/versions.tf` changes, the "OpenTofu lock file" workflow regenerates the lock for
Linux, macOS and Windows and prints it base64-encoded in its log; commit that.
