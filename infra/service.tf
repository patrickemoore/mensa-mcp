resource "google_service_account" "runtime" {
  account_id   = "${local.name}-run"
  display_name = "mensa-mcp Cloud Run service"

  depends_on = [google_project_service.this]
}

resource "google_cloud_run_v2_service" "this" {
  name                = local.name
  location            = var.region
  ingress             = "INGRESS_TRAFFIC_ALL"
  deletion_protection = false

  # Public on purpose: menus are public and MCP clients cannot send Google IAM
  # tokens. The only non-MCP route, /budget, checks a Google OIDC token itself.
  invoker_iam_disabled = true

  template {
    service_account                  = google_service_account.runtime.email
    max_instance_request_concurrency = 40
    timeout                          = "60s"

    # Scale to zero when idle, and never more than one instance, which bounds
    # what the service can cost before the budget cap acts.
    scaling {
      min_instance_count = 0
      max_instance_count = 1
    }

    containers {
      image = "${var.region}-docker.pkg.dev/${var.project_id}/${google_artifact_registry_repository.ghcr.repository_id}/${var.image}"

      resources {
        limits = {
          cpu    = "1"
          memory = "512Mi"
        }
        # Request-based billing: CPU is only billed while a request is in flight.
        cpu_idle          = true
        startup_cpu_boost = true
      }

      # No MCP session state to lose when the instance scales to zero.
      env {
        name  = "FASTMCP_STATELESS_HTTP"
        value = "true"
      }
      env {
        name  = "MENSA_MCP_BASE_URL"
        value = local.base_url
      }
      env {
        name  = "GOOGLE_CLOUD_PROJECT"
        value = var.project_id
      }
      env {
        name  = "MENSA_MCP_BUDGET_SERVICE_ACCOUNT"
        value = google_service_account.budget.email
      }
    }
  }
}
