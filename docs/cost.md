# Cost

The public instance is expected to cost nothing. Every service it uses has a free allowance
far above what a lunch-menu connector needs. Figures are Google's published free tier as of
December 2026; check the linked pages before relying on them.

| Service | Setting | Free allowance per month | Expected use per month |
| --- | --- | --- | --- |
| [Cloud Run](https://cloud.google.com/run/pricing) | Scale to zero, at most 1 instance, 1 vCPU, 512 MiB, request-based billing | 2 million requests, 180,000 vCPU-seconds, 360,000 GiB-seconds | A few thousand requests; well under 10,000 vCPU-seconds |
| [Artifact Registry](https://cloud.google.com/artifact-registry/pricing) | Remote repository caching the image from ghcr.io, keeps 2 versions | 0.5 GB storage | ~0.1 GB |
| [Pub/Sub](https://cloud.google.com/pubsub/pricing) | 1 topic and push subscription for budget updates | 10 GiB of messages | A few hundred small messages |
| [Cloud Billing budgets](https://cloud.google.com/billing/docs/how-to/budgets) | 1 budget of 5 | Free | - |
| [Cloud Storage](https://cloud.google.com/storage/pricing#cloud-storage-always-free) | OpenTofu state bucket in us-central1, versioned | 5 GB in US regions | A few KB |
| Cloud Logging | Default retention | 50 GiB | Request logs only |
| Outbound traffic | Menu answers are a few KB | 1 GiB from North America; Europe is billed per GiB | Well under 1 GiB, so cents at most |

Expected total: **USD 0**, at worst a few cents of egress from Zurich.

The upstream menu sites are read at most once an hour per page (in-memory cache), so a busy
instance does not turn into more traffic to food2050 or ETH.

## Hard spending limit

Google Cloud has no built-in spending cap, so the deployment builds one (Google's documented
pattern, the same as in olat-mcp): a budget of 5 in the billing account's currency publishes
every update to Pub/Sub, Pub/Sub pushes it to the service's `/budget` route, and once the
month's cost reaches the budget the service unlinks billing from its own project. Unlinking
stops everything in the project, so nothing more can be charged. Emails go out at 50 and 90
percent first, and when a forecast says the month will pass the budget.

`/budget` only acts on requests carrying a Google-signed OIDC token for the dedicated
`mensa-mcp-budget` service account with the service's own URL as audience; anyone else gets
401 or 403. The route only exists when `MENSA_MCP_BUDGET_SERVICE_ACCOUNT` is set, so local
and self-hosted runs do not have it. The runtime service account holds
`roles/billing.projectManager` on the project, which allows unlinking billing and nothing
else on the billing side.

The honest limit: Google reports cost with a delay of several hours, sometimes up to a day,
so the cap acts on old numbers. What can be spent in that gap is bounded by the setup itself:
at most one instance with 1 vCPU, billed only while it answers. Kept busy around the clock,
that is about USD 2 a day, and only after the free allowance is used up, which alone takes
about two days of non-stop requests. A runaway bug or a stranger hammering the public URL
therefore overshoots the 5 by a few dollars at most, not by hundreds.

After the cap fires the instance is down until billing is linked again
(`gcloud billing projects link PROJECT_ID --billing-account=...`) and the next deploy runs.
If billing stays unlinked for long, Google may delete the project's resources; a deploy
recreates them.

## Fallback

If Google Cloud stops being an option, or its IPs get blocked by a menu source, the same
container runs on a small VPS (e.g. Hetzner CX22, about EUR 4 a month) behind Caddy.
