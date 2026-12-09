# Reading the project needs the Cloud Resource Manager API, and enabling the
# services below needs Service Usage. scripts/gcp-bootstrap.sh turns both on,
# with Cloud Storage for the state bucket, before the first apply.
data "google_project" "this" {}

locals {
  name = "mensa-mcp"

  # Cloud Run URLs are deterministic, so the service can know its own URL
  # before it exists (the budget push needs it as the token audience).
  base_url = "https://${local.name}-${data.google_project.this.number}.${var.region}.run.app"

  services = [
    "artifactregistry.googleapis.com",
    "billingbudgets.googleapis.com",
    "cloudbilling.googleapis.com",
    "iam.googleapis.com",
    "pubsub.googleapis.com",
    "run.googleapis.com",
  ]
}

resource "google_project_service" "this" {
  for_each = toset(local.services)

  service            = each.value
  disable_on_destroy = false
}
